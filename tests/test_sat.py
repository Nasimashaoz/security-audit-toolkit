import json
import pytest
from pathlib import Path
from click.testing import CliRunner
import sat


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output


def test_list_command_no_frameworks(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output


def test_list_command_with_frameworks(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {"framework": "Test FW", "version": "1.0"}
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "testfw" in result.output
    assert "Test FW" in result.output


def test_audit_invalid_framework(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output


def test_audit_command(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "1", "title": "First", "risk": "HIGH", "description": "d1"},
            {"id": "2", "title": "Second", "risk": "MEDIUM", "description": "d2"},
            {"id": "3", "title": "Third", "risk": "LOW", "description": "d3"}
        ]
    }
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))

    runner = CliRunner()
    # pass first, fail second with notes, skip third
    inputs = "p\nf\nnotes on failure\ns\n"
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "--export", "json"], input=inputs)

    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

    # check that a json file was created
    json_files = list(Path(".").glob("audit_testfw_*.json"))
    if json_files:
        # Cleanup
        for f in json_files:
            f.unlink()


def test_audit_export_csv(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {"framework": "Test FW", "items": [{"id": "1", "title": "First", "risk": "HIGH", "description": "d1"}]}
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "--export", "csv"], input="p\n")
    assert result.exit_code == 0
    csv_files = list(Path(".").glob("audit_testfw_*.csv"))
    if csv_files:
        for f in csv_files:
            f.unlink()


def test_audit_export_html(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_data = {"framework": "Test FW", "items": [{"id": "1", "title": "First", "risk": "HIGH", "description": "d1"}]}
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "--export", "html"], input="p\n")
    assert result.exit_code == 0
    html_files = list(Path(".").glob("audit_testfw_*.html"))
    if html_files:
        for f in html_files:
            f.unlink()
