import pytest
import os
import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "list" in result.output
    assert "audit" in result.output

def test_cli_list_empty(runner, tmp_path, monkeypatch):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_list_with_frameworks(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "iso27001" in result.output
    assert "nist" in result.output
    assert "owasp" in result.output

def test_cli_audit_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output
    assert "Available: " in result.output

def test_cli_audit_valid_interactive(runner, tmp_path, monkeypatch):
    import sat

    # Create a dummy framework for reliable testing
    dummy_fw = tmp_path / "dummy.json"
    dummy_data = {
        "framework": "Dummy Framework",
        "version": "1.0",
        "items": [
            {"id": "D1", "title": "Pass item", "risk": "LOW", "description": "pass"},
            {"id": "D2", "title": "Fail item", "risk": "CRITICAL", "description": "fail"},
            {"id": "D3", "title": "Skip item", "risk": "MEDIUM", "description": "skip"},
            {"id": "D4", "title": "Default item", "risk": "HIGH", "description": "default"}
        ]
    }
    dummy_fw.write_text(json.dumps(dummy_data))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # 'p' for pass, 'f' then 'bad stuff' for fail with notes, 's' for skip, '\n' for default skip
    result = runner.invoke(cli, ["audit", "-f", "dummy"], input="p\nf\nbad stuff\ns\n\n")

    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 25.0%" in result.output

def test_cli_audit_exports(runner, tmp_path, monkeypatch):
    import sat

    dummy_fw = tmp_path / "dummy.json"
    dummy_data = {
        "framework": "Dummy Export",
        "items": [
            {"id": "E1", "title": "Export Test", "risk": "LOW", "description": "desc"}
        ]
    }
    dummy_fw.write_text(json.dumps(dummy_data))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    json_out = tmp_path / "out.json"
    csv_out = tmp_path / "out.csv"
    html_out = tmp_path / "out.html"

    # Test JSON export
    result_json = runner.invoke(cli, ["audit", "-f", "dummy", "-e", "json", "-o", str(json_out)], input="p\n")
    assert result_json.exit_code == 0
    assert json_out.exists()
    assert "Report exported" in result_json.output

    with open(json_out) as f:
        data = json.load(f)
        assert data["framework"].upper() == "DUMMY EXPORT"
        assert data["score"] == 100.0
        assert data["results"][0]["status"] == "PASS"

    # Test CSV export
    result_csv = runner.invoke(cli, ["audit", "-f", "dummy", "-e", "csv", "-o", str(csv_out)], input="f\nnotes\n")
    assert result_csv.exit_code == 0
    assert csv_out.exists()
    content_csv = csv_out.read_text()
    assert "FAIL" in content_csv
    assert "notes" in content_csv

    # Test HTML export
    result_html = runner.invoke(cli, ["audit", "-f", "dummy", "-e", "html", "-o", str(html_out)], input="s\n")
    assert result_html.exit_code == 0
    assert html_out.exists()
    content_html = html_out.read_text()
    assert "DUMMY EXPORT" in content_html.upper()
    assert "SKIP" in content_html

    # Test default output file name generation (no -o specified)
    # CD into tmp so it generates there
    os.chdir(tmp_path)
    result_default = runner.invoke(cli, ["audit", "-f", "dummy", "-e", "json"], input="p\n")
    assert result_default.exit_code == 0
    out_files = list(tmp_path.glob("audit_dummy_*.json"))
    assert len(out_files) == 1
    os.chdir(Path(__file__).parent.parent) # reset

def test_cli_audit_empty_items(runner, tmp_path, monkeypatch):
    import sat
    dummy_fw = tmp_path / "dummy.json"
    dummy_data = {
        "framework": "Dummy Export",
        "items": []
    }
    dummy_fw.write_text(json.dumps(dummy_data))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "-f", "dummy"])
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 0" in result.output
    assert "Score  : 0%" in result.output
