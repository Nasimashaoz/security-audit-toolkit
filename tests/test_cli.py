import json
import pytest
from click.testing import CliRunner
from sat import cli
from unittest.mock import patch

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_list(runner, tmp_path):
    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        result = runner.invoke(cli, ["list"])
        assert result.exit_code == 0
        assert "No frameworks found" in result.output

        # Add a framework
        fw_path = tmp_path / "testfw.json"
        fw_path.write_text('{"framework": "Test FW", "items": []}')

        result2 = runner.invoke(cli, ["list"])
        assert result2.exit_code == 0
        assert "testfw" in result2.output

def test_cli_list_bad_framework(runner, tmp_path):
    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        with patch("sat.load_checklist", side_effect=FileNotFoundError):
            with patch("sat.get_available_frameworks", return_value=["testfw"]):
                result = runner.invoke(cli, ["list"])
                assert result.exit_code == 1
                assert "Framework 'testfw' not found" in result.output

def test_cli_audit_missing_framework(runner, tmp_path):
    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        result = runner.invoke(cli, ["audit", "-f", "missing"])
        assert result.exit_code == 1
        assert "Framework 'missing' not found" in result.output

def test_cli_audit_pass_fail_skip(runner, tmp_path):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": [
            {"id": "1", "title": "Item 1"},
            {"id": "2", "title": "Item 2"},
            {"id": "3", "title": "Item 3"},
        ]
    }))

    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        # inputs: p (pass), f (fail), note for fail, s (skip)
        result = runner.invoke(cli, ["audit", "-f", "testfw"], input="p\nf\nbad\ns\n")
        assert result.exit_code == 0
        assert "Passed : 1" in result.output
        assert "Failed : 1" in result.output
        assert "Skipped: 1" in result.output
        assert "Score  : 33.3%" in result.output

def test_cli_audit_exports(runner, tmp_path):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text(json.dumps({
        "framework": "Test FW",
        "items": [
            {"id": "1", "title": "Item 1"}
        ]
    }))

    out_json = tmp_path / "out.json"
    out_csv = tmp_path / "out.csv"
    out_html = tmp_path / "out.html"

    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        # JSON
        result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_json)], input="p\n")
        assert result.exit_code == 0
        assert out_json.exists()

        # CSV
        result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_csv)], input="p\n")
        assert result.exit_code == 0
        assert out_csv.exists()

        # HTML
        result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input="p\n")
        assert result.exit_code == 0
        assert out_html.exists()
