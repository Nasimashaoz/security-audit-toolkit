import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli
import sat

def test_cli_audit_missing_framework(tmp_path, monkeypatch):
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", empty_dir)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_cli_audit_success(tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    data = {
        "framework": "Test Framework",
        "items": [
            {"id": "1", "title": "Test 1", "risk": "HIGH"},
            {"id": "2", "title": "Test 2", "risk": "MEDIUM"},
            {"id": "3", "title": "Test 3", "risk": "LOW"}
        ]
    }
    with open(fw_dir / "testfw.json", "w") as f:
        json.dump(data, f)
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    runner = CliRunner()
    # P, F, S
    result = runner.invoke(cli, ["audit", "-f", "testfw"], input="p\nf\nOops\ns\n")
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_cli_audit_export_json(tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    data = {"framework": "Test Framework", "items": [{"id": "1", "title": "Test 1"}]}
    with open(fw_dir / "testfw.json", "w") as f:
        json.dump(data, f)
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    out_file = tmp_path / "out.json"
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()

    with open(out_file) as f:
        exported = json.load(f)
    assert exported["framework"] == "Test Framework"
    assert exported["score"] == 100.0

def test_cli_audit_export_csv_and_html(tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    data = {"framework": "Test Framework", "items": [{"id": "1", "title": "Test 1"}]}
    with open(fw_dir / "testfw.json", "w") as f:
        json.dump(data, f)
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    out_csv = tmp_path / "out.csv"
    runner = CliRunner()
    result_csv = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result_csv.exit_code == 0
    assert out_csv.exists()

    out_html = tmp_path / "out.html"
    result_html = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result_html.exit_code == 0
    assert out_html.exists()
