import pytest
from click.testing import CliRunner
import os
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_list_frameworks(runner):
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert 'Available Audit Frameworks' in result.output
    assert 'owasp' in result.output
    assert 'nist' in result.output
    assert 'iso27001' in result.output

def test_audit_owasp_pass_all(runner):
    # OWASP has 10 items, passing all with 'p'
    inputs = 'p\n' * 10
    result = runner.invoke(cli, ['audit', '-f', 'owasp'], input=inputs)
    assert result.exit_code == 0
    assert 'Passed : 10' in result.output
    assert 'Score  : 100.0%' in result.output

def test_audit_nist_fail_all(runner):
    # NIST has 10 items, failing all with 'f' then notes 'test'
    inputs = 'f\ntest\n' * 10
    result = runner.invoke(cli, ['audit', '-f', 'nist'], input=inputs)
    assert result.exit_code == 0
    assert 'Failed : 10' in result.output
    assert 'Score  : 0.0%' in result.output

def test_audit_iso27001_skip_all(runner):
    # ISO27001 has 10 items, skipping all with 's'
    inputs = 's\n' * 10
    result = runner.invoke(cli, ['audit', '-f', 'iso27001'], input=inputs)
    assert result.exit_code == 0
    assert 'Skipped: 10' in result.output
    assert 'Score  : 0.0%' in result.output

def test_audit_export_json(runner):
    inputs = 'p\n' * 10
    out_file = 'test_export.json'
    result = runner.invoke(cli, ['audit', '-f', 'owasp', '-e', 'json', '-o', out_file], input=inputs)
    assert result.exit_code == 0
    assert os.path.exists(out_file)
    os.remove(out_file)

def test_audit_export_csv(runner):
    inputs = 'p\n' * 10
    out_file = 'test_export.csv'
    result = runner.invoke(cli, ['audit', '-f', 'owasp', '-e', 'csv', '-o', out_file], input=inputs)
    assert result.exit_code == 0
    assert os.path.exists(out_file)
    os.remove(out_file)

def test_audit_export_html(runner):
    inputs = 'p\n' * 10
    out_file = 'test_export.html'
    result = runner.invoke(cli, ['audit', '-f', 'owasp', '-e', 'html', '-o', out_file], input=inputs)
    assert result.exit_code == 0
    assert os.path.exists(out_file)
    os.remove(out_file)

def test_audit_invalid_framework(runner):
    result = runner.invoke(cli, ['audit', '-f', 'invalid_framework'])
    assert result.exit_code == 1
    assert "Framework 'invalid_framework' not found." in result.output
