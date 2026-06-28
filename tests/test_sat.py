import pytest
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_list_command_no_frameworks(monkeypatch):
    runner = CliRunner()
    monkeypatch.setattr("sat.list_frameworks", lambda: [])
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command(tmp_path, monkeypatch):
    # Need to mock click.prompt for interactive input, or use the runner's input
    runner = CliRunner()

    # OWASP has 10 items. We'll answer Pass, Fail, Skip, etc.
    # We will pass 10 'p' answers
    inputs = "p\n" * 10

    # We will export to a temp dir to avoid leaving files
    export_file = tmp_path / "report.json"

    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json", "--output", str(export_file)], input=inputs)
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Score  : 100.0%" in result.output
    assert export_file.exists()

def test_audit_command_failure_notes(tmp_path):
    runner = CliRunner()

    # Let's say we fail the first one and provide a note, then skip the rest
    inputs = "f\nmy fail note\n" + ("s\n" * 9)

    export_file = tmp_path / "report.csv"

    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv", "--output", str(export_file)], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output
    assert export_file.exists()

    content = export_file.read_text()
    assert "my fail note" in content

def test_audit_command_export_html(tmp_path):
    runner = CliRunner()

    # Let's say we pass the first one, then skip the rest
    inputs = "p\n" + ("s\n" * 9)

    export_file = tmp_path / "report.html"

    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html", "--output", str(export_file)], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 10.0%" in result.output
    assert export_file.exists()

    content = export_file.read_text()
    assert "Security Audit Report" in content
    assert "10.0%" in content

def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output
