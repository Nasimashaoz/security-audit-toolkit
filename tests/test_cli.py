import pytest
import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli, list, audit, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command_with_frameworks(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    # create dummy frameworks
    fw1 = tmp_path / "fw1.json"
    fw1.write_text(json.dumps({"framework": "FW 1", "version": "1.0"}))
    fw2 = tmp_path / "fw2.json"
    fw2.write_text("invalid json") # To trigger FileNotFoundError or JSON Decode error, wait load_checklist doesn't catch JSONDecodeError, lets use missing file mock logic

    # We mock get_available_frameworks or just create valid and invalid JSON.
    # The current sat list logic expects valid JSON. Let's create two valid.
    fw2.write_text(json.dumps({"framework": "FW 2", "version": "2.0"}))

    # And one missing JSON file to hit the except block in list command
    # Instead of monkeypatching the function which list ignores if we don't mock it to read the dir,
    # let's just make get_available_frameworks return a missing file along with the others
    monkeypatch.setattr("sat.get_available_frameworks", lambda x: ["fw1", "fw2", "missingfw"])

    result = runner.invoke(list)
    assert result.exit_code == 0
    assert "FW 1" in result.output
    assert "FW 2" in result.output
    assert "Missing JSON file" in result.output

def test_list_command_no_frameworks(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(list)
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(audit, ["-f", "missingfw"])
    assert result.exit_code == 1
    assert "Framework 'missingfw' not found" in result.output

def test_audit_interactive_and_export(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    # Create dummy framework
    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "1", "title": "Test 1", "risk": "CRITICAL"},
            {"id": "2", "title": "Test 2", "risk": "HIGH"},
            {"id": "3", "title": "Test 3", "risk": "LOW"}
        ]
    }
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))

    # We will simulate input: Pass, Fail (with notes), Skip
    user_inputs = "p\nf\nSome Note\ns\n"

    out_json = tmp_path / "out.json"
    result = runner.invoke(audit, ["-f", "testfw", "-e", "json", "-o", str(out_json)], input=user_inputs)

    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

    assert out_json.exists()
    out_data = json.loads(out_json.read_text())
    assert out_data["score"] == round((1/3)*100, 1)
    assert len(out_data["results"]) == 3
    assert out_data["results"][0]["status"] == "PASS"
    assert out_data["results"][1]["status"] == "FAIL"
    assert out_data["results"][1]["notes"] == "Some Note"
    assert out_data["results"][2]["status"] == "SKIP"

def test_audit_export_csv(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_data = {"framework": "Test FW", "items": [{"id": "1", "title": "Test 1", "risk": "LOW"}]}
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))

    out_csv = tmp_path / "out.csv"
    result = runner.invoke(audit, ["-f", "testfw", "-e", "csv", "-o", str(out_csv)], input="p\n")

    assert result.exit_code == 0
    assert out_csv.exists()
    assert "1,Test 1,LOW,PASS" in out_csv.read_text()

def test_audit_export_html(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_data = {"framework": "Test FW", "items": [{"id": "1", "title": "Test 1", "risk": "LOW"}]}
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))

    out_html = tmp_path / "out.html"
    result = runner.invoke(audit, ["-f", "testfw", "-e", "html", "-o", str(out_html)], input="f\nnote\n")

    assert result.exit_code == 0
    assert out_html.exists()
    assert "<td style='color:red'>FAIL</td>" in out_html.read_text()

def test_audit_no_items(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_data = {"framework": "Empty FW"} # No items array
    (tmp_path / "emptyfw.json").write_text(json.dumps(fw_data))

    result = runner.invoke(audit, ["-f", "emptyfw"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
