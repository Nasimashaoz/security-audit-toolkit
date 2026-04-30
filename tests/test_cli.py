import pytest
import os
import json
import csv
from click.testing import CliRunner
from unittest.mock import patch, MagicMock
from pathlib import Path
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

@patch("sat.get_available_frameworks")
@patch("sat.load_checklist")
def test_list_command_success(mock_load, mock_get, runner):
    mock_get.return_value = ["framework1", "framework2"]
    mock_load.side_effect = [
        {"framework": "Framework One", "version": "1.0"},
        {"framework": "Framework Two", "version": "2.0"}
    ]
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Framework One (v1.0)" in result.output
    assert "Framework Two (v2.0)" in result.output

@patch("sat.get_available_frameworks")
def test_list_command_empty(mock_get, runner):
    mock_get.return_value = []
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

@patch("sat.get_available_frameworks")
@patch("sat.load_checklist")
def test_list_command_file_not_found(mock_load, mock_get, runner):
    mock_get.return_value = ["framework1"]
    mock_load.side_effect = FileNotFoundError()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0 # we just swallow this exception inside list()

@patch("sat.load_checklist")
@patch("sat.get_available_frameworks")
def test_audit_command_not_found(mock_get, mock_load, runner):
    mock_load.side_effect = FileNotFoundError()
    mock_get.return_value = ["available1"]
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

@patch("sat.load_checklist")
def test_audit_command_pass_fail_skip(mock_load, runner):
    mock_load.return_value = {
        "framework": "TEST",
        "items": [
            {"id": "A1", "title": "Test 1", "risk": "HIGH", "description": "desc1"},
            {"id": "A2", "title": "Test 2", "risk": "LOW"},
            {"id": "A3", "title": "Test 3"}
        ]
    }

    # input for prompts: Pass, Fail + Note, Skip
    result = runner.invoke(cli, ["audit", "--framework", "test"], input="p\nf\nMy Note\ns\n")
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

@patch("sat.load_checklist")
def test_audit_command_export_json(mock_load, runner, tmp_path):
    mock_load.return_value = {
        "framework": "TEST",
        "items": [{"id": "A1", "title": "Test 1"}]
    }
    output_file = tmp_path / "test_out.json"
    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "json", "--output", str(output_file)], input="p\n")
    assert result.exit_code == 0
    assert output_file.exists()

    with open(output_file, "r") as f:
        data = json.load(f)
        assert data["framework"] == "TEST"
        assert len(data["results"]) == 1

@patch("sat.load_checklist")
def test_audit_command_export_csv(mock_load, runner, tmp_path):
    mock_load.return_value = {
        "framework": "TEST",
        "items": [{"id": "A1", "title": "Test 1"}]
    }
    output_file = tmp_path / "test_out.csv"
    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "csv", "--output", str(output_file)], input="p\n")
    assert result.exit_code == 0
    assert output_file.exists()

@patch("sat.load_checklist")
def test_audit_command_export_html(mock_load, runner, tmp_path):
    mock_load.return_value = {
        "framework": "TEST",
        "items": [{"id": "A1", "title": "Test 1"}]
    }
    output_file = tmp_path / "test_out.html"
    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "html", "--output", str(output_file)], input="p\n")
    assert result.exit_code == 0
    assert output_file.exists()

@patch("sat.load_checklist")
def test_audit_command_export_no_output_file(mock_load, runner):
    mock_load.return_value = {
        "framework": "TEST",
        "items": [{"id": "A1", "title": "Test 1"}]
    }
    # It should automatically generate the filename
    with patch("sat.export_json") as mock_export:
        result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "json"], input="p\n")
        assert result.exit_code == 0
        assert mock_export.called
        assert mock_export.call_args[0][3].startswith("audit_test_")

def test_audit_empty_items(runner):
    with patch("sat.load_checklist") as mock_load:
        mock_load.return_value = {"framework": "TEST", "items": []}
        result = runner.invoke(cli, ["audit", "--framework", "test"])
        assert result.exit_code == 0
        assert "Score  : 0%" in result.output
