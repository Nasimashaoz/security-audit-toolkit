import json
import pytest
from click.testing import CliRunner
from sat import cli
import sat

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def mock_frameworks(tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    owasp_data = {
        "framework": "OWASP Test",
        "version": "1.0",
        "items": [
            {"id": "A01", "title": "Test Item 1", "risk": "HIGH", "description": "Desc 1"},
            {"id": "A02", "title": "Test Item 2", "risk": "MEDIUM"},
            {"id": "A03", "title": "Test Item 3", "risk": "LOW"}
        ]
    }
    with open(fw_dir / "owasp.json", "w") as f:
        json.dump(owasp_data, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)
    return fw_dir

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "list" in result.output
    assert "audit" in result.output

def test_list_frameworks(runner, mock_frameworks):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "OWASP Test (v1.0)" in result.output

def test_list_frameworks_empty(runner, tmp_path, monkeypatch):
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", empty_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_frameworks_corrupt_file(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    (fw_dir / "corrupt.json").touch()

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output

def test_audit_not_found(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output
    assert "Available: owasp" in result.output

def test_audit_interactive_and_export(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "report.json"

    # We have 3 items in the mock:
    # 1. p (PASS)
    # 2. f (FAIL) -> prompt for notes -> "fix this"
    # 3. s (SKIP)
    inputs = "p\nf\nfix this\ns\n"

    result = runner.invoke(
        cli,
        ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)],
        input=inputs
    )

    assert result.exit_code == 0
    assert "OWASP TEST" in result.output or "OWASP Test" in result.output
    assert "Items     : 3" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
        assert data["score"] == 33.3
        assert len(data["results"]) == 3
        assert data["results"][0]["status"] == "PASS"
        assert data["results"][1]["status"] == "FAIL"
        assert data["results"][1]["notes"] == "fix this"
        assert data["results"][2]["status"] == "SKIP"

def test_audit_csv_export(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "report.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input="p\np\np\n")
    assert result.exit_code == 0
    assert out_file.exists()
    assert "Score  : 100.0%" in result.output

def test_audit_html_export(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "report.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input="p\np\np\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_empty_items(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    empty_fw = {"framework": "Empty", "items": []}
    with open(fw_dir / "empty.json", "w") as f:
        json.dump(empty_fw, f)

    result = runner.invoke(cli, ["audit", "-f", "empty"], input="")
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
