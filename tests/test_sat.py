import pytest
import json
from click.testing import CliRunner
from sat import cli, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    # Empty dir
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

    # With framework
    fw_file = tmp_path / "mock.json"
    fw_file.write_text('{"framework": "Mock FW", "version": "1.0", "items": []}')
    result2 = runner.invoke(cli, ["list"])
    assert result2.exit_code == 0
    assert "Mock FW" in result2.output

def test_list_command_missing_framework(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    (tmp_path / "broken.json").touch()
    # It will hit the pass in the except block when load_checklist fails
    monkeypatch.setattr("sat.load_checklist", lambda *args: (_ for _ in ()).throw(FileNotFoundError))
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "broken" not in result.output

def test_audit_missing_framework(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_success(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "testfw.json"
    fw_file.write_text(json.dumps({
        "framework": "Test FW",
        "items": [
            {"id": "T1", "title": "Test 1"},
            {"id": "T2", "title": "Test 2"},
            {"id": "T3", "title": "Test 3"}
        ]
    }))

    out_file = tmp_path / "report.json"

    # Inputs: pass, fail (with note), skip
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_file)], input="p\nf\nfailure note\ns\n")
    assert result.exit_code == 0
    assert "Test FW" in result.output
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["score"] == 33.3

    results = data["results"]
    assert results[0]["status"] == "PASS"
    assert results[1]["status"] == "FAIL"
    assert results[1]["notes"] == "failure note"
    assert results[2]["status"] == "SKIP"

def test_audit_export_csv(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "testcsv.json"
    fw_file.write_text(json.dumps({"framework": "CSV FW", "items": [{"id": "T1", "title": "Test 1"}]}))
    result = runner.invoke(cli, ["audit", "-f", "testcsv", "-e", "csv"], input="p\n")
    assert result.exit_code == 0
    assert "Report exported to audit_testcsv_" in result.output

def test_audit_export_html(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "testhtml.json"
    fw_file.write_text(json.dumps({"framework": "HTML FW", "items": [{"id": "T1", "title": "Test 1"}]}))
    result = runner.invoke(cli, ["audit", "-f", "testhtml", "-e", "html"], input="s\n")
    assert result.exit_code == 0
    assert "Report exported to audit_testhtml_" in result.output

def test_audit_no_items(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_file = tmp_path / "empty.json"
    fw_file.write_text(json.dumps({"framework": "Empty", "items": []}))
    result = runner.invoke(cli, ["audit", "-f", "empty"], input="")
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
