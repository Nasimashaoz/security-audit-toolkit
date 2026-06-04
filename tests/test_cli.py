import pytest
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(monkeypatch, tmp_path):
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_cli_list_empty(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_owasp_interactive_pass():
    runner = CliRunner()
    # Provide 'p\n' for every item in OWASP
    # OWASP has 10 items
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="p\n"*10)
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Framework : OWASP" in result.output
    assert "Passed : 10" in result.output
    assert "Score  : 100.0%" in result.output

def test_cli_audit_owasp_interactive_fail_and_skip():
    runner = CliRunner()
    # 1 fail with notes, 1 skip, 8 pass
    inputs = "f\nNotes for fail\ns\n" + "p\n"*8
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Passed : 8" in result.output
    assert "Score  : 80.0%" in result.output

def test_cli_audit_export_json(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input="p\n"*10)
    assert result.exit_code == 0
    assert out_file.exists()
    assert "Report exported to" in result.output

def test_cli_audit_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input="p\n"*10)
    assert result.exit_code == 0
    assert out_file.exists()
    assert "Report exported to" in result.output

def test_cli_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input="p\n"*10)
    assert result.exit_code == 0
    assert out_file.exists()
    assert "Report exported to" in result.output

def test_cli_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output
