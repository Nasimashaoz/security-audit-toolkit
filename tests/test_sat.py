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

def test_cli_list(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    # Empty dir
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

    # With framework
    fw_path = tmp_path / "mock.json"
    data = {"framework": "Mock Framework", "version": "1.0", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "mock" in result.output
    assert "Mock Framework" in result.output

def test_cli_audit_missing_framework(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_cli_audit_interactive(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "mock.json"
    data = {
        "framework": "Mock Framework",
        "items": [
            {"id": "A01", "title": "Test 1"},
            {"id": "A02", "title": "Test 2"},
            {"id": "A03", "title": "Test 3"}
        ]
    }
    with open(fw_path, "w") as f:
        json.dump(data, f)

    # Inputs: p (pass), f (fail) -> notes (test notes), s (skip)
    inputs = "p\nf\ntest notes\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "json", "-o", str(tmp_path / "out.json")], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output
    assert "Report exported" in result.output

    with open(tmp_path / "out.json") as f:
        exported = json.load(f)
    assert exported["score"] == 33.3
    assert len(exported["results"]) == 3
    assert exported["results"][0]["status"] == "PASS"
    assert exported["results"][1]["status"] == "FAIL"
    assert exported["results"][1]["notes"] == "test notes"
    assert exported["results"][2]["status"] == "SKIP"

def test_cli_audit_csv_html_export(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "mock.json"
    data = {
        "framework": "Mock Framework",
        "items": [{"id": "A01", "title": "Test 1"}]
    }
    with open(fw_path, "w") as f:
        json.dump(data, f)

    # CSV export
    result_csv = runner.invoke(cli, ["audit", "-f", "mock", "-e", "csv", "-o", str(tmp_path / "out.csv")], input="p\n")
    assert result_csv.exit_code == 0
    assert (tmp_path / "out.csv").exists()

    # HTML export
    result_html = runner.invoke(cli, ["audit", "-f", "mock", "-e", "html", "-o", str(tmp_path / "out.html")], input="f\nnotes\n")
    assert result_html.exit_code == 0
    assert (tmp_path / "out.html").exists()

def test_cli_audit_no_export_and_empty_items(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "mock.json"
    data = {
        "framework": "Mock Framework",
        "items": []
    }
    with open(fw_path, "w") as f:
        json.dump(data, f)

    result = runner.invoke(cli, ["audit", "-f", "mock"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

def test_cli_list_with_missing_json(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    # The get_available_frameworks reads stem from glob, so we mock load_checklist to fail.
    # Actually, if we touch a .json but it's not a valid json or we delete it before load, we can trigger it.

    fw_path = tmp_path / "mock.json"
    fw_path.touch() # Create empty file, but load_checklist will throw json.decoder.JSONDecodeError not FileNotFoundError...
    # Wait, load_checklist raises FileNotFoundError if it doesn't exist.
    # But how can it be in get_available_frameworks (which checks glob) but then not exist in load_checklist?
    # If the file is a dangling symlink? Or deleted concurrently?
    # Let's just mock load_checklist to raise FileNotFoundError.
    import sat
    original_load = sat.load_checklist
    def mock_load(path, fw):
        raise FileNotFoundError()
    monkeypatch.setattr(sat, "load_checklist", mock_load)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
