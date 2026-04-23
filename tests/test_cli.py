import json
import pytest
from click.testing import CliRunner
from sat import cli

def test_list_command():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "doesnotexist"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_skip_all():
    runner = CliRunner()
    # Provide 's' for skip to all prompts
    # owasp has 10 items
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input="s\n" * 10)
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Passed : 0" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_pass_all_and_export_json(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.json"
    result = runner.invoke(cli, [
        "audit", "--framework", "owasp", "--export", "json", "--output", str(out_file)
    ], input="p\n" * 10)

    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Score  : 100.0%" in result.output
    assert out_file.exists()

    data = json.loads(out_file.read_text())
    assert data["score"] == 100.0
    assert len(data["results"]) == 10

def test_audit_mixed_and_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.csv"
    # p, f (with notes), s ... we will just send 10 inputs
    inputs = "p\nf\nnotes for failure\ns\n" + "p\n" * 7
    result = runner.invoke(cli, [
        "audit", "--framework", "owasp", "--export", "csv", "--output", str(out_file)
    ], input=inputs)

    assert result.exit_code == 0
    assert "Failed : 1" in result.output
    assert out_file.exists()
    content = out_file.read_text()
    assert "notes for failure" in content
