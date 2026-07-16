import os
import json
from click.testing import CliRunner
from sat import cli

def test_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_audit_pass_all():
    runner = CliRunner()
    # 10 items in owasp.json
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="p\n" * 10)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 0" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_fail_all():
    runner = CliRunner()
    # Each 'f' prompts for notes
    inputs = "f\ntest note\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Failed : 10" in result.output
    assert "Skipped: 0" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_skip_all():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="s\n" * 10)
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_export(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test_out.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input="s\n" * 10)
    assert result.exit_code == 0
    assert out_file.exists()

    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "OWASP Top 10"

def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missingfw"])
    assert result.exit_code == 1
    assert "Framework 'missingfw' not found." in result.output

def test_list_empty_frameworks(monkeypatch, tmp_path):
    from sat import FRAMEWORKS_DIR
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_export_csv_html(tmp_path):
    runner = CliRunner()
    csv_file = tmp_path / "test_out.csv"
    html_file = tmp_path / "test_out.html"

    result_csv = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(csv_file)], input="s\n" * 10)
    assert result_csv.exit_code == 0
    assert csv_file.exists()

    result_html = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(html_file)], input="s\n" * 10)
    assert result_html.exit_code == 0
    assert html_file.exists()
