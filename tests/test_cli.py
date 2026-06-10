import json
import pytest
from click.testing import CliRunner
from sat import cli, list_frameworks, load_framework

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner, monkeypatch):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output

def test_list_command_no_frameworks(runner, monkeypatch):
    monkeypatch.setattr("sat.list_frameworks", lambda: [])
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command(runner, tmp_path, monkeypatch):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": [
            {"id": "T1", "title": "Test 1", "risk": "HIGH", "description": "D1"}
        ]
    }))

    def mock_load(name):
        if name == "testfw":
            return json.loads(fw_path.read_text())
        raise FileNotFoundError  # pragma: no cover

    monkeypatch.setattr("sat.load_framework", mock_load)

    result = runner.invoke(cli, ["audit", "-f", "testfw"], input="p\n")
    assert result.exit_code == 0
    assert "Test FW" in result.output
    assert "Score  : 100.0%" in result.output


def test_audit_fail_and_skip(runner, tmp_path, monkeypatch):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": [
            {"id": "T1", "title": "Test 1", "risk": "HIGH", "description": "D1"},
            {"id": "T2", "title": "Test 2", "risk": "LOW"}
        ]
    }))

    def mock_load(name):
        return json.loads(fw_path.read_text())

    monkeypatch.setattr("sat.load_framework", mock_load)

    # f for fail, "note text" for notes, s for skip
    result = runner.invoke(cli, ["audit", "-f", "testfw"], input="f\nnote text\ns\n")
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_load_framework_not_found(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_export_json(runner, tmp_path, monkeypatch):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": [{"id": "T1", "title": "Test 1", "risk": "HIGH", "description": "D1"}]
    }))
    monkeypatch.setattr("sat.load_framework", lambda name: json.loads(fw_path.read_text()))

    out_json = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_json)], input="p\n")
    assert result.exit_code == 0
    assert out_json.exists()
    assert "Test FW" in out_json.read_text()

def test_audit_export_csv(runner, tmp_path, monkeypatch):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": [{"id": "T1", "title": "Test 1", "risk": "HIGH", "description": "D1"}]
    }))
    monkeypatch.setattr("sat.load_framework", lambda name: json.loads(fw_path.read_text()))

    out_csv = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result.exit_code == 0
    assert out_csv.exists()
    assert "T1,Test 1,HIGH,PASS" in out_csv.read_text()

def test_audit_export_html(runner, tmp_path, monkeypatch):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": [{"id": "T1", "title": "Test 1", "risk": "HIGH", "description": "D1"}]
    }))
    monkeypatch.setattr("sat.load_framework", lambda name: json.loads(fw_path.read_text()))

    out_html = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result.exit_code == 0
    assert out_html.exists()
    assert "Test FW" in out_html.read_text()

def test_audit_export_html_fail_skip(runner, tmp_path, monkeypatch):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": [{"id": "T1", "title": "Test 1", "risk": "HIGH", "description": "D1"},
                  {"id": "T2", "title": "Test 2", "risk": "LOW"}]
    }))
    monkeypatch.setattr("sat.load_framework", lambda name: json.loads(fw_path.read_text()))

    out_html = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input="f\nnote text\ns\n")
    assert result.exit_code == 0
    assert out_html.exists()
    assert "red" in out_html.read_text()
    assert "gray" in out_html.read_text()

def test_audit_no_items(runner, tmp_path, monkeypatch):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": []
    }))
    monkeypatch.setattr("sat.load_framework", lambda name: json.loads(fw_path.read_text()))

    result = runner.invoke(cli, ["audit", "-f", "testfw"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

def test_sat_import_error(monkeypatch):
    import sys
    import importlib

    # Hide rich module
    original_import = __import__
    def mock_import(name, *args, **kwargs):
        if name == "rich":
            raise ImportError("mock error")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr("builtins.__import__", mock_import)

    # Remove sat from sys.modules to force reload
    if "sat" in sys.modules:
        del sys.modules["sat"]

    with pytest.raises(SystemExit) as exc:
        importlib.import_module("sat")
    assert exc.value.code == 1
