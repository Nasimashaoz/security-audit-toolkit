import pytest
import os
import json
import csv
from pathlib import Path
from click.testing import CliRunner
from sat import cli, load_framework, list_frameworks, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output

def test_cli_list_no_frameworks(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_cli_audit_owasp_all_pass(runner, monkeypatch, tmp_path):
    # OWASP has 10 items.
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Score  : 100.0%" in result.output

def test_cli_audit_owasp_mixed_results(runner):
    # p, f (with notes), s, then p for remaining 7
    inputs = "p\nf\nMy fail note\ns\n" + "p\n" * 7
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 8" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 80.0%" in result.output

def test_cli_audit_export_json(runner, tmp_path):
    out_file = tmp_path / "test_out.json"
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "OWASP Top 10"
    assert data["score"] == 0.0

def test_cli_audit_export_csv(runner, tmp_path):
    out_file = tmp_path / "test_out.csv"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert "id,title,risk,status,notes" in content

def test_cli_audit_export_html(runner, tmp_path):
    out_file = tmp_path / "test_out.html"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert "<html>" in content
    assert "Security Audit Report" in content

def test_cli_audit_empty_items(runner, monkeypatch, tmp_path):
    fw_file = tmp_path / "empty.json"
    fw_file.write_text(json.dumps({"framework": "Empty Framework"}))
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
