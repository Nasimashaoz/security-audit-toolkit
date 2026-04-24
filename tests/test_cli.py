import pytest
import os
import json
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_list_command(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_audit_invalid_framework(runner):
    result = runner.invoke(cli, ["audit", "-f", "invalid_framework"])
    assert result.exit_code == 1
    assert "Framework 'invalid_framework' not found" in result.output

def test_audit_skip_all(runner):
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="s\n" * 10)
    assert result.exit_code == 0
    assert "Framework : OWASP Top 10" in result.output
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_pass_fail(runner):
    # OWASP has 10 items. We'll pass 5, fail 5
    inputs = "p\n" * 5 + "f\nnote1\nf\nnote2\nf\nnote3\nf\nnote4\nf\nnote5\n"
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 5" in result.output
    assert "Failed : 5" in result.output
    assert "Score  : 50.0%" in result.output

def test_audit_export_json(runner, tmp_path):
    out_file = tmp_path / "report.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "json", "--output", str(out_file)], input="s\n" * 10)
    assert result.exit_code == 0
    assert "Report exported to" in result.output
    assert out_file.exists()

    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "OWASP Top 10"
        assert len(data["results"]) == 10

def test_audit_export_csv(runner, tmp_path):
    out_file = tmp_path / "report.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "csv", "--output", str(out_file)], input="s\n" * 10)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_html(runner, tmp_path):
    out_file = tmp_path / "report.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "html", "--output", str(out_file)], input="s\n" * 10)
    assert result.exit_code == 0
    assert out_file.exists()
