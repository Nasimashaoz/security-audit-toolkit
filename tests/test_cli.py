import pytest
from click.testing import CliRunner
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

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_audit_command(runner, monkeypatch):
    # Simulate a run with passing answers
    inputs = "p\n" * 15 # Provide enough inputs for the framework items
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_command_fail_and_skip(runner):
    # Pass, Fail, Skip, etc.
    inputs = "p\nf\nnotes here\ns\n" + "p\n" * 15
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output

def test_audit_export_json(runner, tmp_path, monkeypatch):
    out_file = tmp_path / "test_out.json"
    inputs = "p\n" * 15
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_csv(runner, tmp_path):
    out_file = tmp_path / "test_out.csv"
    inputs = "p\n" * 15
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_html(runner, tmp_path):
    out_file = tmp_path / "test_out.html"
    inputs = "p\n" * 15
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_list_command_no_frameworks(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output
