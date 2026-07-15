import pytest
import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    # Test empty
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

    # Test with framework
    (tmp_path / "mockfw.json").write_text(json.dumps({"framework": "Mock FW", "version": "1.0", "items": []}))
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "mockfw" in result.output
    assert "Mock FW" in result.output

def test_audit_missing_framework(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_audit_success(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_data = {
        "framework": "Mock FW",
        "items": [
            {"id": "A1", "title": "Pass Check", "risk": "LOW"},
            {"id": "A2", "title": "Fail Check", "risk": "HIGH"},
            {"id": "A3", "title": "Skip Check", "risk": "MEDIUM"}
        ]
    }
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))

    # Inputs: pass for A1, fail for A2, notes for A2, skip for A3
    inputs = "p\nf\nfailure note\ns\n"

    # without exports
    result = runner.invoke(cli, ["audit", "-f", "testfw"], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 33.3%" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

    # test outputs for different formats
    for ext in ["json", "csv", "html"]:
        out_file = tmp_path / f"out.{ext}"
        result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", ext, "-o", str(out_file)], input=inputs)
        assert result.exit_code == 0
        assert f"Report exported to {out_file}" in result.output
        assert out_file.exists()
