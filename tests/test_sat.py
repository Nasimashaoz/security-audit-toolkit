import pytest
import json
import csv
from click.testing import CliRunner
from sat import cli, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output

def test_list_frameworks_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_pass_fail_skip(runner, tmp_path, monkeypatch):
    mock_fw = tmp_path / "mock.json"
    mock_data = {
        "framework": "Mock FW",
        "items": [
            {"id": "M1", "title": "Mock Pass", "risk": "LOW"},
            {"id": "M2", "title": "Mock Fail", "risk": "HIGH"},
            {"id": "M3", "title": "Mock Skip", "risk": "MEDIUM"},
            {"id": "M4", "title": "Mock Invalid Loop", "risk": "LOW"}
        ]
    }
    with open(mock_fw, "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    # inputs: p (pass), f (fail), note for fail, s (skip), x (invalid), s (skip invalid)
    user_input = "p\nf\nfailure note\ns\nx\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "mock"], input=user_input)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 25.0%" in result.output

def test_audit_empty_items(runner, tmp_path, monkeypatch):
    mock_fw = tmp_path / "mock.json"
    mock_data = {"framework": "Mock FW"}
    with open(mock_fw, "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "mock"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

def test_audit_export_json(runner, tmp_path, monkeypatch):
    mock_fw = tmp_path / "mock.json"
    mock_data = {"framework": "Mock FW", "items": [{"id": "M1", "title": "Mock 1"}]}
    with open(mock_fw, "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.json"

    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "json", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_csv(runner, tmp_path, monkeypatch):
    mock_fw = tmp_path / "mock.json"
    mock_data = {"framework": "Mock FW", "items": [{"id": "M1", "title": "Mock 1"}]}
    with open(mock_fw, "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.csv"

    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "csv", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_html(runner, tmp_path, monkeypatch):
    mock_fw = tmp_path / "mock.json"
    mock_data = {"framework": "Mock FW", "items": [{"id": "M1", "title": "Mock 1"}]}
    with open(mock_fw, "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.html"

    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "html", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_default_filename(runner, tmp_path, monkeypatch):
    mock_fw = tmp_path / "mock.json"
    mock_data = {"framework": "Mock FW", "items": [{"id": "M1", "title": "Mock 1"}]}
    with open(mock_fw, "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    # We cd to tmp_path so the default file writes there
    import os
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "json"], input="p\n")
        assert result.exit_code == 0
        exported = list(tmp_path.glob("audit_mock_*.json"))
        assert len(exported) == 1
    finally:
        os.chdir(old_cwd)
