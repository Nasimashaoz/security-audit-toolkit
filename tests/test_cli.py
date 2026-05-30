from click.testing import CliRunner
import pytest
from sat import cli

import json
import sat

def test_cli_base_command():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list_command(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    fw1 = tmp_path / "test_fw.json"
    with open(fw1, "w") as f:
        json.dump({"framework": "Test FW", "version": "1.0"}, f)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])

    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "test_fw" in result.output
    assert "Test FW" in result.output

def test_cli_list_command_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])

    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_command(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    fw1 = tmp_path / "test_fw.json"
    with open(fw1, "w") as f:
        json.dump({
            "framework": "Test FW",
            "items": [
                {"id": "A01", "title": "First", "risk": "CRITICAL"},
                {"id": "A02", "title": "Second"},
                {"id": "A03", "title": "Third"}
            ]
        }, f)

    out_file = tmp_path / "out.json"

    runner = CliRunner()
    # pass, fail (with note), skip
    inputs = "p\nf\nmy note\ns\n"
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "json", "-o", str(out_file)], input=inputs)

    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["score"] == 33.3
    assert data["results"][1]["notes"] == "my note"

def test_cli_audit_command_export_csv_html(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    fw1 = tmp_path / "test_fw.json"
    with open(fw1, "w") as f:
        json.dump({"framework": "Test FW", "items": [{"id": "A01", "title": "First"}]}, f)

    out_csv = tmp_path / "out.csv"
    out_html = tmp_path / "out.html"

    runner = CliRunner()

    # Test CSV
    result_csv = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result_csv.exit_code == 0
    assert out_csv.exists()

    # Test HTML
    result_html = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result_html.exit_code == 0
    assert out_html.exists()

def test_cli_audit_command_missing_framework(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missing_fw"])

    assert result.exit_code == 1
    assert "Framework 'missing_fw' not found" in result.output
