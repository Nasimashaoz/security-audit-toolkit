import pytest
import json
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output

def test_list_command_empty(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command_broken_json(runner, monkeypatch, tmp_path):
    (tmp_path / "broken.json").write_text("{bad json")
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "broken" not in result.output # Skip on exception

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_command_interactive(runner, monkeypatch, tmp_path):
    test_fw = tmp_path / "testfw.json"
    data = {
        "framework": "Test FW",
        "items": [
            {"id": "1", "title": "First", "risk": "CRITICAL"},
            {"id": "2", "title": "Second"},
            {"id": "3", "title": "Third"}
        ]
    }
    with open(test_fw, "w") as f:
        json.dump(data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # Inputs:
    # 1. 'p' -> pass
    # 2. 'f' -> fail
    # 3. 'bad reason' -> notes for failure
    # 4. 's' -> skip
    inputs = "p\nf\nbad reason\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "testfw"], input=inputs)

    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_audit_command_export(runner, monkeypatch, tmp_path):
    test_fw = tmp_path / "testfw2.json"
    data = {
        "framework": "Test FW 2",
        "items": [
            {"id": "1", "title": "First"}
        ]
    }
    with open(test_fw, "w") as f:
        json.dump(data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    out_file = tmp_path / "report.json"

    result = runner.invoke(cli, ["audit", "-f", "testfw2", "-e", "json", "-o", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()
    with open(out_file) as f:
        report = json.load(f)
    assert report["score"] == 100.0

def test_audit_command_export_csv_html(runner, monkeypatch, tmp_path):
    test_fw = tmp_path / "testfw3.json"
    data = {
        "framework": "Test FW 3",
        "items": [
            {"id": "1", "title": "First"}
        ]
    }
    with open(test_fw, "w") as f:
        json.dump(data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # Test CSV export
    out_csv = tmp_path / "report.csv"
    result_csv = runner.invoke(cli, ["audit", "-f", "testfw3", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result_csv.exit_code == 0
    assert out_csv.exists()

    # Test HTML export
    out_html = tmp_path / "report.html"
    result_html = runner.invoke(cli, ["audit", "-f", "testfw3", "-e", "html", "-o", str(out_html)], input="f\nnotes\n")
    assert result_html.exit_code == 0
    assert out_html.exists()
