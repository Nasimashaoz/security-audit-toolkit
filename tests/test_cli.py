import json
import pytest
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command_empty(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command_with_frameworks(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "test_fw.json"
    fw_file.write_text(json.dumps({"framework": "Test Framework", "version": "1.0"}))

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "test_fw" in result.output
    assert "Test Framework" in result.output

def test_audit_missing_framework(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "--framework", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_audit_success(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "test_fw.json"
    fw_data = {
        "framework": "Test Framework",
        "items": [
            {"id": "T1", "title": "Test 1"},
            {"id": "T2", "title": "Test 2"},
            {"id": "T3", "title": "Test 3"}
        ]
    }
    fw_file.write_text(json.dumps(fw_data))

    # Inputs:
    # 1st item: p (pass)
    # 2nd item: f (fail) -> then enter notes "failed it"
    # 3rd item: s (skip)
    user_input = "p\nf\nfailed it\ns\n"

    out_file = tmp_path / "report.json"
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "json", "-o", str(out_file)], input=user_input)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

    assert out_file.exists()
    report = json.loads(out_file.read_text())
    assert report["score"] == 33.3
    assert len(report["results"]) == 3
    assert report["results"][0]["status"] == "PASS"
    assert report["results"][1]["status"] == "FAIL"
    assert report["results"][1]["notes"] == "failed it"
    assert report["results"][2]["status"] == "SKIP"

def test_audit_export_csv_html(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "test_fw.json"
    fw_data = {
        "framework": "Test Framework",
        "items": [{"id": "T1", "title": "Test 1"}]
    }
    fw_file.write_text(json.dumps(fw_data))

    # Test CSV
    out_csv = tmp_path / "report.csv"
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result.exit_code == 0
    assert out_csv.exists()

    # Test HTML
    out_html = tmp_path / "report.html"
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result.exit_code == 0
    assert out_html.exists()

def test_audit_no_items(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "test_fw.json"
    fw_data = {"framework": "Test Framework", "items": []}
    fw_file.write_text(json.dumps(fw_data))

    result = runner.invoke(cli, ["audit", "-f", "test_fw"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

def test_audit_default_export_filename(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    fw_file = tmp_path / "test_fw.json"
    fw_data = {"framework": "Test Framework", "items": []}
    fw_file.write_text(json.dumps(fw_data))

    import os
    original_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "json"])
        assert result.exit_code == 0
        json_files = list(tmp_path.glob("audit_test_fw_*.json"))
        assert len(json_files) == 1
    finally:
        os.chdir(original_cwd)
