import pytest
from click.testing import CliRunner
from sat import cli

def test_cli_base_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Run structured security audit checklists" in result.output

def test_cli_version():
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "version 1.0.0" in result.output

def test_cli_list(monkeypatch):
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "iso27001" in result.output
    assert "nist" in result.output

def test_cli_list_empty(monkeypatch):
    import sat
    monkeypatch.setattr(sat, "list_frameworks", lambda: [])
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "doesnotexist"])
    assert result.exit_code == 1
    assert "Framework 'doesnotexist' not found." in result.output

def test_cli_audit_interactive_pass_all():
    runner = CliRunner()
    # OWASP has 10 items, pass all of them
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input="p\n" * 10)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 0" in result.output
    assert "Score  : 100.0%" in result.output

def test_cli_audit_interactive_mixed():
    runner = CliRunner()
    # OWASP has 10 items
    # We will: 1 fail (with note), 2 passes, 7 skips
    input_str = "f\nFailed test note\n" + "p\n" * 2 + "s\n" * 7
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=input_str)
    assert result.exit_code == 0
    assert "Passed : 2" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 7" in result.output
    assert "Score  : 20.0%" in result.output

def test_cli_audit_export_json(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.json"
    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp", "--export", "json", "--output", str(out_file)],
        input="p\n" * 10
    )
    assert result.exit_code == 0
    assert out_file.exists()
    assert "Report exported to" in result.output

def test_cli_audit_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.csv"
    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp", "--export", "csv", "--output", str(out_file)],
        input="p\n" * 10
    )
    assert result.exit_code == 0
    assert out_file.exists()
    assert "Report exported to" in result.output

def test_cli_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.html"
    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp", "--export", "html", "--output", str(out_file)],
        input="p\n" * 10
    )
    assert result.exit_code == 0
    assert out_file.exists()
    assert "Report exported to" in result.output

def test_cli_audit_empty_items(monkeypatch):
    import sat
    # Mock load_framework to return no items
    monkeypatch.setattr(sat, "load_framework", lambda fw: {"framework": fw, "items": []})
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "owasp"])
    assert result.exit_code == 0
    assert "Items     : 0" in result.output
    assert "Score  : 0%" in result.output
