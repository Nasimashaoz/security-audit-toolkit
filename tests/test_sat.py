import pytest
from click.testing import CliRunner
from sat import cli
import os

def test_list_frameworks():
    runner = CliRunner()
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ['audit'])
    assert result.exit_code != 0

def test_audit_nonexistent_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ['audit', '--framework', 'nonexistent'])
    assert result.exit_code != 0
    assert "not found" in result.output

def test_audit_owasp_flow(tmp_path):
    runner = CliRunner()
    # Provide 10 inputs for the 10 items in owasp.json
    inputs = "p\nf\nnotes for failure\ns\np\np\ns\nf\nmore notes\np\np\ns\n"
    out_file = tmp_path / "test_report.json"

    result = runner.invoke(cli, ['audit', '--framework', 'owasp', '--export', 'json', '--output', str(out_file)], input=inputs)

    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Passed :" in result.output
    assert "Report exported to" in result.output
    assert out_file.exists()
