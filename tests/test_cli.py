import json
import pytest
from pathlib import Path
from click.testing import CliRunner
from sat import cli, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_version(runner):
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "version" in result.output

def test_list_command_empty(runner, tmp_path, monkeypatch):
    empty_dir = tmp_path / "empty_frameworks"
    empty_dir.mkdir()
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", empty_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command_with_frameworks(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    # Create a dummy framework file
    with open(fw_dir / "testfw.json", "w") as f:
        json.dump({"framework": "Test Framework", "version": "1.0"}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Test Framework" in result.output
    assert "1.0" in result.output

def test_audit_framework_not_found(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_success(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "A1", "title": "First"},
            {"id": "A2", "title": "Second"},
            {"id": "A3", "title": "Third"}
        ]
    }

    with open(fw_dir / "testfw.json", "w") as f:
        json.dump(fw_data, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)

    # Answers: pass, fail (with note), skip
    inputs = "p\nf\nFailed reason\ns\n"

    # Export all three types to test exporter branches
    json_out = str(tmp_path / "out.json")
    csv_out = str(tmp_path / "out.csv")
    html_out = str(tmp_path / "out.html")

    # 1. JSON
    result1 = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", json_out], input=inputs)
    assert result1.exit_code == 0
    assert "Score" in result1.output
    assert Path(json_out).exists()

    # 2. CSV
    result2 = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", csv_out], input=inputs)
    assert result2.exit_code == 0
    assert Path(csv_out).exists()

    # 3. HTML
    result3 = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", html_out], input=inputs)
    assert result3.exit_code == 0
    assert Path(html_out).exists()
