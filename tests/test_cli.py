from click.testing import CliRunner
import pytest
from unittest.mock import patch

from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ['--help'])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command_with_frameworks(runner):
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

@patch('core.runner.get_available_frameworks')
def test_list_command_no_frameworks(mock_get_frameworks, runner):
    mock_get_frameworks.return_value = []
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_invalid_framework(runner):
    result = runner.invoke(cli, ['audit', '--framework', 'invalid_fw'])
    assert result.exit_code == 1
    assert "Framework 'invalid_fw' not found" in result.output

@patch('click.prompt')
def test_audit_all_passes(mock_prompt, runner):
    # Simulate skipping all initially
    mock_prompt.return_value = 'p'
    result = runner.invoke(cli, ['audit', '--framework', 'owasp'])
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Score  : 100.0%" in result.output

@patch('click.prompt')
def test_audit_all_fails(mock_prompt, runner):
    # Simulate failing all and no notes
    mock_prompt.side_effect = ['f', '', 'f', '', 'f', '', 'f', '', 'f', '', 'f', '', 'f', '', 'f', '', 'f', '', 'f', '']
    result = runner.invoke(cli, ['audit', '--framework', 'owasp'])
    assert result.exit_code == 0
    assert "Failed : 10" in result.output
    assert "Score  : 0.0%" in result.output

@patch('click.prompt')
def test_audit_all_skips(mock_prompt, runner):
    mock_prompt.return_value = 's'
    result = runner.invoke(cli, ['audit', '--framework', 'owasp'])
    assert result.exit_code == 0
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output

@patch('click.prompt')
def test_audit_export_json(mock_prompt, runner, tmp_path):
    mock_prompt.return_value = 'p'
    export_file = tmp_path / "test.json"
    result = runner.invoke(cli, ['audit', '--framework', 'owasp', '--export', 'json', '--output', str(export_file)])
    assert result.exit_code == 0
    assert export_file.exists()
    assert "Report exported" in result.output

@patch('click.prompt')
def test_audit_export_csv(mock_prompt, runner, tmp_path):
    mock_prompt.return_value = 'p'
    export_file = tmp_path / "test.csv"
    result = runner.invoke(cli, ['audit', '--framework', 'owasp', '--export', 'csv', '--output', str(export_file)])
    assert result.exit_code == 0
    assert export_file.exists()

@patch('click.prompt')
def test_audit_export_html(mock_prompt, runner, tmp_path):
    mock_prompt.return_value = 'p'
    export_file = tmp_path / "test.html"
    result = runner.invoke(cli, ['audit', '--framework', 'owasp', '--export', 'html', '--output', str(export_file)])
    assert result.exit_code == 0
    assert export_file.exists()
