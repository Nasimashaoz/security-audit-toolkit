import pytest
import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli, load_framework, list_frameworks

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command_with_frameworks(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    (tmp_path / "mock.json").write_text('{"framework": "Mock Framework", "version": "1.0"}')

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "mock" in result.output
    assert "Mock Framework" in result.output

def test_list_command_no_frameworks(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    mock_data = {
        "framework": "Mock",
        "items": [
            {"id": "1", "title": "Item 1", "risk": "HIGH"},
            {"id": "2", "title": "Item 2"},
            {"id": "3", "title": "Item 3"}
        ]
    }
    (tmp_path / "mock.json").write_text(json.dumps(mock_data))

    # inputs: pass, fail (with note), skip
    inputs = "p\nf\nFailed note\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "mock"], input=inputs)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_audit_empty_items(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    mock_data = {"framework": "Mock", "items": []}
    (tmp_path / "mock.json").write_text(json.dumps(mock_data))

    result = runner.invoke(cli, ["audit", "-f", "mock"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

def test_audit_export(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    mock_data = {
        "framework": "Mock",
        "items": [
            {"id": "1", "title": "Item 1"}
        ]
    }
    (tmp_path / "mock.json").write_text(json.dumps(mock_data))

    out_json = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "json", "-o", str(out_json)], input="p\n")
    assert result.exit_code == 0
    assert out_json.exists()

    out_csv = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result.exit_code == 0
    assert out_csv.exists()

    out_html = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "mock", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result.exit_code == 0
    assert out_html.exists()

def test_audit_missing_framework(runner, tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output
