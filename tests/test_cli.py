import os
from pathlib import Path
from click.testing import CliRunner
from sat import cli

def test_list_command():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_list_command_no_frameworks(tmp_path, monkeypatch):
    from core import runner as core_runner
    monkeypatch.setattr(core_runner, "get_available_frameworks", lambda x: [])
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missing_fw"])
    assert result.exit_code == 1
    assert "Framework 'missing_fw' not found" in result.output

def test_audit_command_skip_all():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="s\n"*10)
    assert result.exit_code == 0
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_command_pass_and_fail():
    runner = CliRunner()
    # 10 questions for owasp
    inputs = "p\n" * 5 + "f\nbad\n" * 5
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 5" in result.output
    assert "Failed : 5" in result.output
    assert "Score  : 50.0%" in result.output

def test_audit_export_json(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input="s\n"*10)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input="s\n"*10)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input="s\n"*10)
    assert result.exit_code == 0
    assert out_file.exists()
