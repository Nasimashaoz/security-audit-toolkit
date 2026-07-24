import os
import json
import csv
from pathlib import Path
from click.testing import CliRunner
import sat

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(monkeypatch, tmp_path):
    # Setup mock framework directory
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {"framework": "Test FW", "version": "1.0"}
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(fw_data, f)

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "Test FW" in result.output

def test_list_frameworks_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_no_export(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "A01", "title": "Test 1"},
            {"id": "A02", "title": "Test 2"},
            {"id": "A03", "title": "Test 3"}
        ]
    }
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(fw_data, f)

    runner = CliRunner()
    # Provide inputs: p (pass), f + note (fail), s (skip)
    inputs = "p\nf\nbad config\ns\n"
    result = runner.invoke(sat.cli, ["audit", "--framework", "testfw"], input=inputs)

    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_audit_export_json(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "A01", "title": "Test 1"}
        ]
    }
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(fw_data, f)

    out_file = tmp_path / "report.json"
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "--framework", "testfw", "--export", "json", "--output", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert "Report exported to" in result.output

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["score"] == 100.0

def test_audit_export_csv(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "A01", "title": "Test 1"}
        ]
    }
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(fw_data, f)

    out_file = tmp_path / "report.csv"
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "--framework", "testfw", "--export", "csv", "--output", str(out_file)], input="f\nnope\n")

    assert result.exit_code == 0

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert rows[0]["status"] == "FAIL"
    assert rows[0]["notes"] == "nope"

def test_audit_export_html(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "A01", "title": "Test 1"}
        ]
    }
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(fw_data, f)

    out_file = tmp_path / "report.html"
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "--framework", "testfw", "--export", "html", "--output", str(out_file)], input="s\n")

    assert result.exit_code == 0

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()
    assert "Test FW" in html
    assert "SKIP" in html
