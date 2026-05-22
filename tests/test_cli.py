import json
import pytest
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner, monkeypatch, tmp_path):
    # Mock FRAMEWORKS_DIR to empty path to test "no frameworks found"
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

    # Add a mock framework
    fw_file = tmp_path / "test_fw.json"
    with open(fw_file, "w") as f:
        json.dump({"framework": "Test Framework", "version": "1.0", "items": []}, f)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "test_fw" in result.output
    assert "Test Framework" in result.output

def test_audit_framework_not_found(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_success(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    fw_file = tmp_path / "test_fw.json"
    with open(fw_file, "w") as f:
        json.dump({
            "framework": "Test FW",
            "items": [
                {"id": "REQ-1", "title": "Check 1"},
                {"id": "REQ-2", "title": "Check 2"},
                {"id": "REQ-3", "title": "Check 3"}
            ]
        }, f)

    # Provide inputs: pass, fail (with note), skip
    result = runner.invoke(cli, ["audit", "-f", "test_fw"], input="p\nf\nfailure reason\ns\n")
    assert result.exit_code == 0
    assert "Score" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_audit_export(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    fw_file = tmp_path / "test_fw.json"
    with open(fw_file, "w") as f:
        json.dump({
            "framework": "Test FW",
            "items": [
                {"id": "REQ-1", "title": "Check 1"}
            ]
        }, f)

    # JSON export
    out_json = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "json", "-o", str(out_json)], input="p\n")
    assert result.exit_code == 0
    assert out_json.exists()

    # CSV export
    out_csv = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result.exit_code == 0
    assert out_csv.exists()

    # HTML export
    out_html = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result.exit_code == 0
    assert out_html.exists()

def test_audit_empty_items(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    fw_file = tmp_path / "test_fw.json"
    with open(fw_file, "w") as f:
        json.dump({
            "framework": "Test FW",
            "items": []
        }, f)

    result = runner.invoke(cli, ["audit", "-f", "test_fw"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
