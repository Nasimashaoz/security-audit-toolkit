import json
from pathlib import Path
from click.testing import CliRunner
import pytest
import sat


def test_cli_base():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output


def test_list_command_with_frameworks(monkeypatch, tmp_path):
    # Setup dummy frameworks
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    (fw_dir / "owasp.json").write_text(json.dumps({"framework": "OWASP Top 10", "version": "2021"}))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "OWASP Top 10" in result.output
    assert "v2021" in result.output


def test_list_command_no_frameworks(monkeypatch, tmp_path):
    fw_dir = tmp_path / "empty_frameworks"
    fw_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output


def test_audit_command_missing_framework(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "--framework", "missing"])
    assert result.exit_code == 1
    assert "not found" in result.output


def test_audit_command_interactive(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    items = [
        {"id": "1", "title": "Pass Item"},
        {"id": "2", "title": "Fail Item"},
        {"id": "3", "title": "Skip Item"},
        {"id": "4", "title": "Invalid then Skip Item"}
    ]
    (fw_dir / "testfw.json").write_text(json.dumps({"framework": "Test FW", "items": items}))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    runner = CliRunner()
    # Inputs:
    # 1: p (pass)
    # 2: f (fail) -> note: bad
    # 3: s (skip)
    # 4: x (invalid, defaults to skip?) Wait, prompt asks for pass/fail/skip. click.prompt loops on invalid if type is strict.
    # Actually, default="s". strip().lower(). Let's just provide 'p', 'f', 'bad', 's', 's'
    result = runner.invoke(sat.cli, ["audit", "--framework", "testfw"], input="p\nf\nbad\ns\nx\n")

    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    # x goes to else branch which skips
    assert "Skipped: 2" in result.output


def test_audit_command_export_json(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    (fw_dir / "testfw.json").write_text(json.dumps({"framework": "Test FW", "items": [{"id": "1", "title": "T1"}]}))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    out_file = tmp_path / "out.json"
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "--framework", "testfw", "--export", "json", "--output", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["results"][0]["status"] == "PASS"


def test_audit_command_export_csv(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    (fw_dir / "testfw.json").write_text(json.dumps({"framework": "Test FW", "items": [{"id": "1", "title": "T1"}]}))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    out_file = tmp_path / "out.csv"
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "--framework", "testfw", "--export", "csv", "--output", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()
    assert "T1" in out_file.read_text()


def test_audit_command_export_html(monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    (fw_dir / "testfw.json").write_text(json.dumps({"framework": "Test FW", "items": [{"id": "1", "title": "T1"}]}))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    out_file = tmp_path / "out.html"
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "--framework", "testfw", "--export", "html", "--output", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()
    assert "<html" in out_file.read_text()
