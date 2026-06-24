import pytest
import json
from click.testing import CliRunner
from sat import cli, load_framework, list_frameworks, FRAMEWORKS_DIR

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_version():
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "version" in result.output

def test_load_framework_success(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    data = {"framework": "TEST", "items": []}
    with open(tmp_path / "test.json", "w") as f:
        json.dump(data, f)

    loaded = load_framework("test")
    assert loaded == data

def test_load_framework_not_found(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    with pytest.raises(SystemExit) as exc:
        load_framework("nonexistent")
    assert exc.value.code == 1

def test_list_command(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    data = {"framework": "TEST", "version": "1.0"}
    with open(tmp_path / "test.json", "w") as f:
        json.dump(data, f)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "test" in result.output
    assert "TEST" in result.output

def test_list_command_empty(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    data = {
        "framework": "TEST",
        "items": [
            {"id": "1", "title": "Test 1", "risk": "HIGH", "description": ""},
            {"id": "2", "title": "Test 2", "risk": "MEDIUM", "description": ""},
            {"id": "3", "title": "Test 3", "risk": "LOW", "description": ""}
        ]
    }
    with open(tmp_path / "test.json", "w") as f:
        json.dump(data, f)

    runner = CliRunner()
    # Provide inputs: pass, fail with notes, skip
    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "json", "--output", str(tmp_path / "out.json")], input="p\nf\nNotes\ns\n")
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

    out_file = tmp_path / "out.json"
    assert out_file.exists()
    with open(out_file) as f:
        out_data = json.load(f)
    assert out_data["framework"] == "TEST"
    assert out_data["results"][0]["status"] == "PASS"
    assert out_data["results"][1]["status"] == "FAIL"
    assert out_data["results"][1]["notes"] == "Notes"
    assert out_data["results"][2]["status"] == "SKIP"

def test_audit_command_export_csv(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    data = {
        "framework": "TEST",
        "items": [{"id": "1", "title": "Test 1", "risk": "HIGH", "description": ""}]
    }
    with open(tmp_path / "test.json", "w") as f:
        json.dump(data, f)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "csv", "--output", str(tmp_path / "out.csv")], input="p\n")
    assert result.exit_code == 0
    assert (tmp_path / "out.csv").exists()

def test_audit_command_export_html(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    data = {
        "framework": "TEST",
        "items": [{"id": "1", "title": "Test 1", "risk": "HIGH", "description": ""}]
    }
    with open(tmp_path / "test.json", "w") as f:
        json.dump(data, f)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "html", "--output", str(tmp_path / "out.html")], input="p\n")
    assert result.exit_code == 0
    assert (tmp_path / "out.html").exists()

def test_audit_command_no_export(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    data = {
        "framework": "TEST",
        "items": [{"id": "1", "title": "Test 1", "risk": "HIGH", "description": ""}]
    }
    with open(tmp_path / "test.json", "w") as f:
        json.dump(data, f)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "test"], input="p\n")
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
