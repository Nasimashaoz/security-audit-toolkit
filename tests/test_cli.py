from click.testing import CliRunner
import pytest
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_cli_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_cli_audit_skip_all(runner):
    # Tests a basic audit flow by skipping all questions.
    # owasp has 10 items, so we provide 's' 10 times.
    inputs = "\n".join(["s"] * 10) + "\n"
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output
