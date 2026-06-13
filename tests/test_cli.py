import json
import csv
from pathlib import Path
from click.testing import CliRunner
from sat import cli

def test_cli_base():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(monkeypatch, tmp_path):
    # Mock framework directory
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    fw1 = fw_dir / "fw1.json"
    with open(fw1, "w") as f:
        json.dump({"framework": "Framework 1", "version": "1.0", "items": []}, f)

    fw2 = fw_dir / "fw2.json"
    with open(fw2, "w") as f:
        json.dump({"framework": "Framework 2", "items": []}, f)

    from sat import FRAMEWORKS_DIR
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "fw1" in result.output
    assert "Framework 1 (v1.0)" in result.output
    assert "fw2" in result.output
    assert "Framework 2 (vN/A)" in result.output

def test_list_command_empty(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_audit_interactive_and_export(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    fw1 = fw_dir / "testfw.json"
    with open(fw1, "w") as f:
        json.dump({
            "framework": "Test FW",
            "items": [
                {"id": "1", "title": "T1", "risk": "CRITICAL"},
                {"id": "2", "title": "T2", "risk": "HIGH"},
                {"id": "3", "title": "T3", "risk": "LOW"}
            ]
        }, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)

    # User inputs: pass, fail (with note), skip
    user_input = "p\nf\nbad thing\ns\n"

    out_json = tmp_path / "report.json"
    out_csv = tmp_path / "report.csv"
    out_html = tmp_path / "report.html"

    runner = CliRunner()

    # Test JSON export
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_json)], input=user_input)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output
    assert out_json.exists()

    with open(out_json) as f:
        data = json.load(f)
    assert data["score"] == 33.3
    assert data["results"][0]["status"] == "PASS"
    assert data["results"][1]["status"] == "FAIL"
    assert data["results"][1]["notes"] == "bad thing"
    assert data["results"][2]["status"] == "SKIP"

    # Test CSV export
    result2 = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_csv)], input=user_input)
    assert result2.exit_code == 0
    assert out_csv.exists()

    # Test HTML export
    result3 = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input=user_input)
    assert result3.exit_code == 0
    assert out_html.exists()

def test_audit_no_export(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    fw1 = fw_dir / "testfw.json"
    with open(fw1, "w") as f:
        json.dump({"framework": "Test FW", "items": [{"id": "1", "title": "T1"}]}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "testfw"], input="p\n")
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_no_items(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    fw1 = fw_dir / "empty.json"
    with open(fw1, "w") as f:
        json.dump({"framework": "Empty FW"}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Items     : 0" in result.output
    assert "Score  : 0%" in result.output
