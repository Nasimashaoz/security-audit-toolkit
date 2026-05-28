from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "audit" in result.output
    assert "list" in result.output
