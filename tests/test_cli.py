import pytest
from click.testing import CliRunner
import json
import os
from pathlib import Path

from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_frameworks_with_data(runner, monkeypatch, tmp_path):
    # Mock framework data
    fw_path = tmp_path / "mock.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Mock FW", "version": "1.0", "items": []}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Mock FW" in result.output
    assert "(v1.0)" in result.output

def test_audit_missing_framework(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_interactive(runner, monkeypatch, tmp_path):
    fw_path = tmp_path / "mock.json"
    data = {
        "framework": "Mock FW",
        "items": [
            {"id": "1", "title": "T1", "risk": "LOW"},
            {"id": "2", "title": "T2", "risk": "HIGH"},
            {"id": "3", "title": "T3", "risk": "CRITICAL"}
        ]
    }
    with open(fw_path, "w") as f:
        json.dump(data, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    # Inputs: pass, fail (with note), skip
    inputs = "p\nf\nfailed note\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "mock"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_audit_export_json(runner, monkeypatch, tmp_path):
    fw_path = tmp_path / "mock.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Mock", "items": [{"id": "1", "title": "T1"}]}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.json"

    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "json", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()
    assert "Report exported" in result.output

def test_audit_export_csv(runner, monkeypatch, tmp_path):
    fw_path = tmp_path / "mock.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Mock", "items": [{"id": "1", "title": "T1"}]}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.csv"

    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "csv", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_html(runner, monkeypatch, tmp_path):
    fw_path = tmp_path / "mock.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Mock", "items": [{"id": "1", "title": "T1"}]}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.html"

    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "html", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_default_filename(runner, monkeypatch, tmp_path):
    fw_path = tmp_path / "mock.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Mock", "items": [{"id": "1", "title": "T1"}]}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    # Run the audit and specify export but no output file.
    # The default filename format is: audit_{framework}_{timestamp}.{export}
    # It will create the file in the current working directory.
    # We should run it inside tmp_path to avoid littering the real dir.

    current_dir = Path.cwd()
    os.chdir(tmp_path)
    try:
        result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "json"], input="p\n")
        assert result.exit_code == 0
        assert "Report exported to audit_mock_" in result.output

        # Verify a file was created
        files = list(tmp_path.glob("audit_mock_*.json"))
        assert len(files) == 1
    finally:
        os.chdir(current_dir)
