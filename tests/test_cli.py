import pytest
import os
import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def mock_framework(tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    fw_file = fw_dir / "testfw.json"
    data = {
        "framework": "TESTFW",
        "version": "1.0",
        "items": [
            {"id": "1", "title": "Test 1", "risk": "HIGH"},
            {"id": "2", "title": "Test 2", "risk": "LOW"},
            {"id": "3", "title": "Test 3", "risk": "MEDIUM"}
        ]
    }
    with open(fw_file, "w") as f:
        json.dump(data, f)

    # Mock the FRAMEWORKS_DIR in sat.py
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)
    return fw_dir

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command_empty(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "empty_frameworks"
    fw_dir.mkdir()
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command(runner, mock_framework):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "testfw" in result.output
    assert "TESTFW" in result.output

def test_audit_not_found(runner, mock_framework):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_command(runner, mock_framework, tmp_path):
    # Items: High, Low, Medium
    # Inputs: pass, fail (with notes), skip
    user_inputs = "p\nf\nMy notes\ns\n"
    out_file = tmp_path / "out.json"

    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_file)], input=user_inputs)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Report exported to" in result.output

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["score"] == 33.3
    assert len(data["results"]) == 3
    assert data["results"][0]["status"] == "PASS"
    assert data["results"][1]["status"] == "FAIL"
    assert data["results"][1]["notes"] == "My notes"
    assert data["results"][2]["status"] == "SKIP"

def test_audit_command_export_without_output_flag(runner, mock_framework, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    user_inputs = "p\np\np\n"

    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv"], input=user_inputs)
    assert result.exit_code == 0
    assert "Passed : 3" in result.output

    csv_files = list(tmp_path.glob("audit_testfw_*.csv"))
    assert len(csv_files) == 1

def test_audit_command_export_html(runner, mock_framework, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    user_inputs = "p\np\np\n"

    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html"], input=user_inputs)
    assert result.exit_code == 0
    assert "Passed : 3" in result.output

    html_files = list(tmp_path.glob("audit_testfw_*.html"))
    assert len(html_files) == 1
