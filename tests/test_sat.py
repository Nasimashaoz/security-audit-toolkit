import pytest
from click.testing import CliRunner
from sat import cli
import json

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output

def test_list_empty_frameworks(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_owasp_p(monkeypatch):
    runner = CliRunner()
    # 10 items, just answer 'p' for all
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_owasp_export_json(monkeypatch, tmp_path):
    runner = CliRunner()
    inputs = "p\n" * 10
    out_file = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["score"] == 100.0
    assert data["framework"] == "OWASP Top 10"
    assert len(data["results"]) == 10

def test_audit_mixed_answers_export_csv(monkeypatch, tmp_path):
    runner = CliRunner()
    inputs = "p\nf\nnotes here\ns\n" + "p\n" * 7
    out_file = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert "id,title,risk,status,notes" in content
    assert "FAIL,notes here" in content

def test_audit_export_html(monkeypatch, tmp_path):
    runner = CliRunner()
    inputs = "p\n" * 10
    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert "<title>Audit Report</title>" in content
    assert "Score: <strong>100.0%</strong>" in content

def test_audit_default_export_filename(monkeypatch, tmp_path):
    import os
    runner = CliRunner()
    inputs = "p\n" * 10
    # Run in tmp_path to not clutter workspace
    cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json"], input=inputs)
        assert result.exit_code == 0
        files = list(tmp_path.glob("audit_owasp_*.json"))
        assert len(files) == 1
    finally:
        os.chdir(cwd)


def test_audit_nist(monkeypatch):
    runner = CliRunner()
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "nist"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output

def test_audit_iso27001(monkeypatch):
    runner = CliRunner()
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "iso27001"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
