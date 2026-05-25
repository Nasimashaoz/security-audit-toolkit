import pytest
from click.testing import CliRunner
import json
import sat
from core import runner

@pytest.fixture
def cli_runner():
    return CliRunner()

def test_cli_help(cli_runner):
    result = cli_runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(cli_runner):
    result = cli_runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_cli_list_no_frameworks(cli_runner, monkeypatch):
    # Mock get_available_frameworks to return empty
    monkeypatch.setattr(runner, "get_available_frameworks", lambda x: [])
    result = cli_runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_owasp_pass(cli_runner):
    # OWASP has 10 items
    inputs = "p\n" * 10
    result = cli_runner.invoke(sat.cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output
    assert "Passed : 10" in result.output

def test_cli_audit_owasp_fail(cli_runner):
    # Input 'f' followed by 'test notes' for all 10 items
    inputs = "f\ntest notes\n" * 10
    result = cli_runner.invoke(sat.cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output
    assert "Failed : 10" in result.output

def test_cli_audit_owasp_skip(cli_runner):
    inputs = "s\n" * 10
    result = cli_runner.invoke(sat.cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output
    assert "Skipped: 10" in result.output

def test_cli_audit_missing_framework(cli_runner):
    result = cli_runner.invoke(sat.cli, ["audit", "--framework", "missing_fw"])
    # click/sys.exit(1) leads to exit_code=1
    assert result.exit_code == 1
    assert "Framework 'missing_fw' not found" in result.output

def test_cli_audit_export_json(cli_runner, tmp_path, monkeypatch):
    # Change dir to tmp_path so the default output file is written there
    # or just patch datetime to give predictable name, but tmp_path is easier
    with monkeypatch.context() as m:
        import os
        m.chdir(tmp_path)

        inputs = "p\n" * 10
        result = cli_runner.invoke(sat.cli, ["audit", "--framework", "owasp", "--export", "json"], input=inputs)
        assert result.exit_code == 0
        assert "Report exported to audit_owasp" in result.output

        json_files = list(tmp_path.glob("*.json"))
        assert len(json_files) == 1
        with open(json_files[0]) as f:
            data = json.load(f)
            assert data["score"] == 100.0

def test_cli_audit_export_csv(cli_runner, tmp_path, monkeypatch):
    with monkeypatch.context() as m:
        m.chdir(tmp_path)

        inputs = "p\n" * 10
        result = cli_runner.invoke(sat.cli, ["audit", "--framework", "owasp", "--export", "csv"], input=inputs)
        assert result.exit_code == 0
        assert "Report exported to audit_owasp" in result.output

        csv_files = list(tmp_path.glob("*.csv"))
        assert len(csv_files) == 1

def test_cli_audit_export_html(cli_runner, tmp_path, monkeypatch):
    with monkeypatch.context() as m:
        m.chdir(tmp_path)

        inputs = "p\n" * 10
        result = cli_runner.invoke(sat.cli, ["audit", "--framework", "owasp", "--export", "html"], input=inputs)
        assert result.exit_code == 0
        assert "Report exported to audit_owasp" in result.output

        html_files = list(tmp_path.glob("*.html"))
        assert len(html_files) == 1
