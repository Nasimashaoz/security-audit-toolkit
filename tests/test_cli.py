import pytest
from click.testing import CliRunner
import sat
import json
from pathlib import Path

@pytest.fixture
def runner():
    return CliRunner()

def test_list_command(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

    fw_path = tmp_path / "testfw.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "TESTFW", "version": "1.0"}, f)

    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "testfw" in result.output
    assert "TESTFW" in result.output

def test_audit_framework_not_found(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(sat.cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_audit_command(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    items = [
        {"id": "1", "title": "T1"},
        {"id": "2", "title": "T2"},
        {"id": "3", "title": "T3"}
    ]
    with open(fw_path, "w") as f:
        json.dump({"framework": "TESTFW", "items": items}, f)

    out_json = tmp_path / "out.json"

    # Inputs: p (pass), f (fail), then notes, s (skip)
    inputs = "p\nf\nbad notes\ns\n"

    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_json)], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 33.3%" in result.output
    assert out_json.exists()

    with open(out_json) as f:
        data = json.load(f)
    assert data["score"] == 33.3
    res = data["results"]
    assert res[0]["status"] == "PASS"
    assert res[1]["status"] == "FAIL"
    assert res[1]["notes"] == "bad notes"
    assert res[2]["status"] == "SKIP"

def test_audit_empty_items(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "empty.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "EMPTY"}, f)

    out_csv = tmp_path / "out.csv"
    result = runner.invoke(sat.cli, ["audit", "-f", "empty", "-e", "csv", "-o", str(out_csv)])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
    assert out_csv.exists()

def test_audit_html_export(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "TESTFW", "items": [{"id": "1", "title": "T1"}]}, f)

    out_html = tmp_path / "out.html"
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result.exit_code == 0
    assert out_html.exists()

def test_audit_no_export(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "TESTFW", "items": [{"id": "1", "title": "T1"}]}, f)

    result = runner.invoke(sat.cli, ["audit", "-f", "testfw"], input="p\n")
    assert result.exit_code == 0
    assert "Report exported" not in result.output
