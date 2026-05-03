import pytest
from click.testing import CliRunner
import json
from pathlib import Path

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
    assert "iso27001" in result.output

def test_list_command_no_frameworks(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command_invalid_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_command_success(runner):
    # Simulate a quick audit for owasp
    # Since owasp has 10 items, we need to provide input for all of them
    # "p" = pass, "f" = fail (requires notes), "s" = skip
    inputs = "p\n" * 5 + "f\nbad\n" * 3 + "s\n" * 2
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 5" in result.output
    assert "Failed : 3" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 50.0%" in result.output

def test_audit_command_export_json(runner, tmp_path):
    out_file = tmp_path / "report.json"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

    with open(out_file, "r") as f:
        data = json.load(f)
        assert data["framework"] == "OWASP Top 10"
        assert data["score"] == 100.0
        assert len(data["results"]) == 10

def test_audit_command_export_csv(runner, tmp_path):
    out_file = tmp_path / "report.csv"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_command_export_html(runner, tmp_path):
    out_file = tmp_path / "report.html"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_command_export_default_output(runner, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json"], input=inputs)
    assert result.exit_code == 0

    # Check if a file starting with audit_owasp_ exists
    files = list(tmp_path.glob("audit_owasp_*.json"))
    assert len(files) == 1

def test_audit_empty_items(runner, tmp_path, monkeypatch):
    # Test division by zero if items list is empty
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "empty.json"
    fw_file.write_text(json.dumps({"framework": "Empty", "items": []}))

    result = runner.invoke(cli, ["audit", "--framework", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
