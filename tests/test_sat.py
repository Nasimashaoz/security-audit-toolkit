import pytest
import json
from click.testing import CliRunner
from sat import cli, load_framework, list_frameworks

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def mock_frameworks(tmp_path, monkeypatch):
    # Setup dummy framework files
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    fw1 = {
        "framework": "FW1",
        "version": "1.0",
        "items": [
            {"id": "I1", "title": "Item 1", "risk": "HIGH", "description": "Desc 1"},
            {"id": "I2", "title": "Item 2"}
        ]
    }
    (fw_dir / "fw1.json").write_text(json.dumps(fw1))
    (fw_dir / "empty.json").write_text(json.dumps({}))

    # Patch sat.py FRAMEWORKS_DIR
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)
    return fw_dir

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner, mock_frameworks):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "fw1" in result.output
    assert "FW1" in result.output
    assert "empty" in result.output

def test_list_frameworks_empty(runner, tmp_path, monkeypatch):
    import sat
    empty_dir = tmp_path / "empty_fw"
    empty_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", empty_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_load_framework_not_found(runner, mock_frameworks):
    # Direct function test for sys.exit
    with pytest.raises(SystemExit) as excinfo:
        load_framework("nonexistent")
    assert excinfo.value.code == 1

def test_audit_missing_framework(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_interactive(runner, mock_frameworks):
    # fw1 has 2 items. Input: pass first, fail second with notes.
    inputs = "p\nf\nTest Notes\n"
    result = runner.invoke(cli, ["audit", "-f", "fw1"], input=inputs)

    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 0" in result.output
    assert "Score  : 50.0%" in result.output

def test_audit_interactive_skip(runner, mock_frameworks):
    # fw1 has 2 items. Input: skip, invalid input (defaults to skip), skip
    inputs = "s\n\n"
    result = runner.invoke(cli, ["audit", "-f", "fw1"], input=inputs)

    assert result.exit_code == 0
    assert "Skipped: 2" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_export_json(runner, mock_frameworks, tmp_path):
    out = tmp_path / "out.json"
    inputs = "p\np\n"
    result = runner.invoke(cli, ["audit", "-f", "fw1", "-e", "json", "-o", str(out)], input=inputs)

    assert result.exit_code == 0
    assert out.exists()
    data = json.loads(out.read_text())
    assert data["framework"] == "FW1"
    assert data["score"] == 100.0

def test_audit_export_csv(runner, mock_frameworks, tmp_path):
    out = tmp_path / "out.csv"
    inputs = "p\np\n"
    result = runner.invoke(cli, ["audit", "-f", "fw1", "-e", "csv", "-o", str(out)], input=inputs)

    assert result.exit_code == 0
    assert out.exists()
    content = out.read_text()
    assert "I1" in content
    assert "PASS" in content

def test_audit_export_html(runner, mock_frameworks, tmp_path):
    out = tmp_path / "out.html"
    inputs = "f\nnotes\np\n"
    result = runner.invoke(cli, ["audit", "-f", "fw1", "-e", "html", "-o", str(out)], input=inputs)

    assert result.exit_code == 0
    assert out.exists()
    content = out.read_text()
    assert "FW1" in content
    assert "FAIL" in content
    assert "notes" in content

def test_audit_export_auto_filename(runner, mock_frameworks, tmp_path, monkeypatch):
    import os
    monkeypatch.chdir(tmp_path)
    inputs = "p\np\n"
    result = runner.invoke(cli, ["audit", "-f", "fw1", "-e", "json"], input=inputs)

    assert result.exit_code == 0
    # Find generated file
    files = list(tmp_path.glob("audit_fw1_*.json"))
    assert len(files) == 1
