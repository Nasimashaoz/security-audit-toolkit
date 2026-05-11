import pytest
from click.testing import CliRunner
import json
import csv
from sat import cli
from unittest.mock import patch
from pathlib import Path

@pytest.fixture
def runner():
    return CliRunner()

@patch("sat.FRAMEWORKS_DIR", Path("/tmp/nonexistent_dir_for_test"))
def test_list_frameworks_empty(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

@patch("sat.FRAMEWORKS_DIR")
def test_list_frameworks_success(mock_fw_dir, runner, tmp_path):
    mock_fw_dir.glob.return_value = [Path("owasp.json")]
    mock_fw_dir.exists.return_value = True

    with patch("sat.load_checklist") as mock_load:
        mock_load.return_value = {"framework": "OWASP", "version": "2021"}
        result = runner.invoke(cli, ["list"])

        assert result.exit_code == 0
        assert "OWASP" in result.output
        assert "(v2021)" in result.output

@patch("sat.FRAMEWORKS_DIR")
def test_audit_missing_framework(mock_fw_dir, runner):
    with patch("sat.load_checklist", side_effect=FileNotFoundError):
        result = runner.invoke(cli, ["audit", "-f", "missing"])
        assert result.exit_code == 1
        assert "Framework 'missing' not found" in result.output

@patch("sat.FRAMEWORKS_DIR")
def test_audit_interactive(mock_fw_dir, runner, tmp_path):
    out_json = tmp_path / "out.json"
    out_csv = tmp_path / "out.csv"
    out_html = tmp_path / "out.html"

    mock_data = {
        "framework": "TESTFW",
        "items": [
            {"id": "T1", "title": "Pass item"},
            {"id": "T2", "title": "Fail item"},
            {"id": "T3", "title": "Skip item"}
        ]
    }

    with patch("sat.load_checklist", return_value=mock_data):
        # p for T1, f for T2 (with notes "bad"), s for T3
        inputs = "p\nf\nbad\ns\n"

        # Test JSON export
        result = runner.invoke(cli, ["audit", "-f", "test", "-e", "json", "-o", str(out_json)], input=inputs)
        assert result.exit_code == 0
        assert "Passed : 1" in result.output
        assert "Failed : 1" in result.output
        assert "Skipped: 1" in result.output
        assert out_json.exists()

        # Test CSV export
        result_csv = runner.invoke(cli, ["audit", "-f", "test", "-e", "csv", "-o", str(out_csv)], input=inputs)
        assert result_csv.exit_code == 0
        assert out_csv.exists()

        # Test HTML export
        result_html = runner.invoke(cli, ["audit", "-f", "test", "-e", "html", "-o", str(out_html)], input=inputs)
        assert result_html.exit_code == 0
        assert out_html.exists()
