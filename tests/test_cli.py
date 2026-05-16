import pytest
import os
import json
from unittest.mock import patch
from click.testing import CliRunner
from sat import cli, FRAMEWORKS_DIR
from pathlib import Path

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_version(runner):
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0

def test_list_frameworks(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output

@patch("sat.get_available_frameworks")
def test_list_frameworks_empty(mock_get, runner):
    mock_get.return_value = []
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_owasp_all_pass(runner):
    # OWASP has 10 items
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output

def test_audit_nist_mixed(runner):
    # mock NIST has a few items, say we do some fail, some skip.
    # to be robust against actual items length:
    with open(FRAMEWORKS_DIR / "nist.json") as f:
        data = json.load(f)
    items_count = len(data["items"])

    inputs = "f\nnotes here\n" + "s\n" * (items_count - 1)
    result = runner.invoke(cli, ["audit", "-f", "nist"], input=inputs)
    assert result.exit_code == 0
    assert "Failed : 1" in result.output

def test_audit_iso27001_with_export_json(runner, tmp_path):
    out_file = tmp_path / "out.json"

    with open(FRAMEWORKS_DIR / "iso27001.json") as f:
        data = json.load(f)
    items_count = len(data["items"])

    inputs = "s\n" * items_count
    result = runner.invoke(cli, ["audit", "-f", "iso27001", "-e", "json", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_csv(runner, tmp_path):
    out_file = tmp_path / "out.csv"
    with open(FRAMEWORKS_DIR / "owasp.json") as f:
        data = json.load(f)
    inputs = "p\n" * len(data["items"])
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

@patch('sat.datetime')
def test_audit_export_html_default_output(mock_dt, runner, tmp_path):
    from datetime import datetime
    mock_dt.now.return_value = datetime(2023, 1, 1, 12, 0, 0)
    mock_dt.now.side_effect = lambda: datetime(2023, 1, 1, 12, 0, 0) # Just in case

    # Run in tmp_path to not dirty repo
    os.chdir(tmp_path)
    with open(FRAMEWORKS_DIR / "owasp.json") as f:
        data = json.load(f)
    inputs = "p\n" * len(data["items"])
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html"], input=inputs)
    assert result.exit_code == 0

    expected_file = Path("audit_owasp_20230101_120000.html")
    assert expected_file.exists()
