import pytest
import json
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_list_command(runner):
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_audit_command_skip_all(runner):
    # OWASP has 10 items. We skip all by feeding "s\n" 10 times.
    inputs = "s\n" * 10
    result = runner.invoke(cli, ['audit', '--framework', 'owasp'], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_command_pass_all(runner):
    # OWASP has 10 items. We pass all by feeding "p\n" 10 times.
    inputs = "p\n" * 10
    result = runner.invoke(cli, ['audit', '--framework', 'owasp'], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 0" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_command_export_json(runner, tmp_path):
    output_file = tmp_path / "export.json"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ['audit', '--framework', 'owasp', '--export', 'json', '--output', str(output_file)], input=inputs)
    assert result.exit_code == 0
    assert output_file.exists()

    with open(output_file) as f:
        data = json.load(f)

    assert data["score"] == 100.0
    assert data["framework"] == "OWASP Top 10"
    assert len(data["results"]) == 10

def test_audit_command_missing_framework(runner):
    result = runner.invoke(cli, ['audit', '--framework', 'missing_fw'])
    assert result.exit_code == 1
    assert "Framework 'missing_fw' not found." in result.output
