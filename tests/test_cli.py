import json
import pytest
from pathlib import Path
from click.testing import CliRunner
from unittest.mock import patch
from sat import cli, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_version(runner):
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "version" in result.output

@patch('sat.list_frameworks')
def test_cli_list_empty(mock_list, runner):
    mock_list.return_value = []
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

@patch('sat.list_frameworks')
@patch('sat.load_framework')
def test_cli_list_with_frameworks(mock_load, mock_list, runner):
    mock_list.return_value = ["mock_fw"]
    mock_load.return_value = {"framework": "MOCK Framework", "version": "1.0"}

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "mock_fw" in result.output
    assert "MOCK Framework" in result.output

@patch('sat.load_checklist')
def test_audit_framework_not_found(mock_load_checklist, runner):
    mock_load_checklist.side_effect = FileNotFoundError
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output

@patch('sat.load_framework')
def test_audit_interactive(mock_load, runner):
    mock_load.return_value = {
        "framework": "MOCK",
        "items": [
            {"id": "1", "title": "First", "risk": "HIGH"},
            {"id": "2", "title": "Second", "risk": "MEDIUM"},
            {"id": "3", "title": "Third", "risk": "LOW"}
        ]
    }

    # inputs:
    # item 1: pass (p)
    # item 2: fail (f), notes: "test note"
    # item 3: skip (s)
    result = runner.invoke(cli, ["audit", "--framework", "mock"], input="p\nf\ntest note\ns\n")

    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

@patch('sat.load_framework')
def test_audit_empty_items(mock_load, runner):
    mock_load.return_value = {
        "framework": "MOCK",
        "items": []
    }
    result = runner.invoke(cli, ["audit", "--framework", "mock"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

@patch('sat.load_framework')
def test_audit_export_json(mock_load, runner, tmp_path):
    mock_load.return_value = {
        "framework": "MOCK",
        "items": [{"id": "1", "title": "First"}]
    }
    out_file = tmp_path / "out.json"

    result = runner.invoke(cli, ["audit", "--framework", "mock", "--export", "json", "--output", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()

@patch('sat.load_framework')
def test_audit_export_csv(mock_load, runner, tmp_path):
    mock_load.return_value = {
        "framework": "MOCK",
        "items": [{"id": "1", "title": "First"}]
    }
    out_file = tmp_path / "out.csv"

    result = runner.invoke(cli, ["audit", "--framework", "mock", "--export", "csv", "--output", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()

@patch('sat.load_framework')
def test_audit_export_html(mock_load, runner, tmp_path):
    mock_load.return_value = {
        "framework": "MOCK",
        "items": [{"id": "1", "title": "First"}]
    }
    out_file = tmp_path / "out.html"

    result = runner.invoke(cli, ["audit", "--framework", "mock", "--export", "html", "--output", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()
