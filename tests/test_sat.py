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

def test_audit_command_invalid_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_command_success(mocker, tmp_path):
    runner = CliRunner()
    # Mocking prompt to always answer 'p' for pass
    mocker.patch('click.prompt', return_value='p')

    out_file = tmp_path / "report.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "json", "--output", str(out_file)])

    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Framework :" in result.output
    assert "Audit Summary" in result.output
    assert "Passed : 10" in result.output
    assert "Score  : 100.0%" in result.output
    assert "Report exported" in result.output
    assert out_file.exists()
