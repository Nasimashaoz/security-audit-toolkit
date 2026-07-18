import pytest
from click.testing import CliRunner
import json
import os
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
    # Assuming frameworks directory has at least OWASP, NIST, ISO27001
    assert "owasp" in result.output.lower() or "nist" in result.output.lower() or "iso27001" in result.output.lower()

def test_audit_not_found(runner):
    result = runner.invoke(cli, ["audit", "--framework", "non_existent_framework"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_run_skip_all(runner):
    # Select owasp framework since it exists
    # Provide 's' for each prompt
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input="s\n" * 20)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 0" in result.output
    assert "Failed : 0" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_run_pass_all(runner):
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input="p\n" * 20)
    assert result.exit_code == 0
    assert "Passed :" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_run_fail_with_notes(runner):
    # 'f' then note 'test note', followed by skips
    inputs = "f\nmy_test_note\n" + "s\n" * 19
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Failed : 1" in result.output

def test_audit_export_json(runner, tmp_path):
    output_path = tmp_path / "export.json"
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json", "--output", str(output_path)], input="s\n" * 20)
    assert result.exit_code == 0
    assert output_path.exists()

    with open(output_path) as f:
        data = json.load(f)
    assert "framework" in data
    assert "score" in data
    assert "results" in data

def test_audit_export_csv(runner, tmp_path):
    output_path = tmp_path / "export.csv"
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv", "--output", str(output_path)], input="s\n" * 20)
    assert result.exit_code == 0
    assert output_path.exists()

def test_audit_export_html(runner, tmp_path):
    output_path = tmp_path / "export.html"
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html", "--output", str(output_path)], input="s\n" * 20)
    assert result.exit_code == 0
    assert output_path.exists()

def test_list_command_empty_frameworks(runner, monkeypatch, tmp_path):
    # Create empty dir for frameworks
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()

    # Mock runner.get_available_frameworks to return empty list
    import sat
    monkeypatch.setattr(sat.runner, "get_available_frameworks", lambda x: [])

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output
