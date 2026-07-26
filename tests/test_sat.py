import pytest
from click.testing import CliRunner
from sat import cli
import json

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_list_frameworks_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_owasp_pass_all(runner):
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output

def test_audit_owasp_mixed(runner):
    # p, f (with note), s, and 7 more p
    inputs = "p\nf\nbad config\ns\n" + "p\n" * 7
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 8" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_audit_export_json(runner, tmp_path):
    out_file = tmp_path / "test.json"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["score"] == 100.0

def test_audit_export_csv(runner, tmp_path):
    out_file = tmp_path / "test.csv"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert "id,title,risk,status,notes" in content

def test_audit_export_html(runner, tmp_path):
    out_file = tmp_path / "test.html"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert "Audit Report" in content

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output
