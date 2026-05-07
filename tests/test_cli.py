import pytest
from click.testing import CliRunner
from sat import cli, list_frameworks
import json
from pathlib import Path
import sat

def test_list_frameworks(tmp_path, monkeypatch):
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_list_frameworks_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_framework(tmp_path, monkeypatch):
    # we can use owasp and mock the user input
    runner = CliRunner()
    # pass, fail, skip
    inputs = "p\nf\nnotes\ns\n" * 10 # to ensure enough inputs
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed" in result.output
    assert "Failed" in result.output

def test_audit_export_json(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.json"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert "framework" in data
    assert "results" in data

def test_audit_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.csv"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    assert "id,title,risk,status,notes" in out_file.read_text()

def test_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.html"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    assert "<html" in out_file.read_text()

def test_audit_empty_items(tmp_path, monkeypatch):
    empty_fw = tmp_path / "empty.json"
    empty_fw.write_text('{"framework": "empty", "items": []}')
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0" in result.output

def test_audit_export_auto_name(monkeypatch, tmp_path):
    # change dir to tmp_path to see file created
    import os
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        runner = CliRunner()
        inputs = "p\n" * 10
        result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json"], input=inputs)
        assert result.exit_code == 0
        files = list(tmp_path.glob("*.json"))
        assert len(files) == 1
    finally:
        os.chdir(old_cwd)
