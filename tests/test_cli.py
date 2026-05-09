import pytest
from click.testing import CliRunner
from sat import cli
import json
from unittest.mock import patch

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_group(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_list_command_empty(runner, tmp_path):
    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        result = runner.invoke(cli, ["list"])
        assert result.exit_code == 0
        assert "No frameworks found" in result.output

def test_audit_command_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_command_basic(runner, tmp_path):
    # Mock framework data
    data = {"framework": "TEST", "items": [{"id": "1", "title": "T1"}]}
    fw_path = tmp_path / "testfw.json"
    with open(fw_path, "w") as f:
        json.dump(data, f)

    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        # Provide "p" (pass) as input
        result = runner.invoke(cli, ["audit", "-f", "testfw"], input="p\n")
        assert result.exit_code == 0
        assert "Security Audit Toolkit" in result.output
        assert "TEST" in result.output
        assert "Passed : 1" in result.output
        assert "Score  : 100.0%" in result.output

def test_audit_command_answers_and_export(runner, tmp_path):
    # Multiple items to test different answers and empty list edge case division by zero handled? Let's add multiple items.
    data = {
        "framework": "TEST",
        "items": [
            {"id": "1", "title": "T1"}, # Pass
            {"id": "2", "title": "T2"}, # Fail, with note
            {"id": "3", "title": "T3"}  # Skip (default)
        ]
    }
    fw_path = tmp_path / "testfw2.json"
    with open(fw_path, "w") as f:
        json.dump(data, f)

    out_file = tmp_path / "out.json"

    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        # Inputs: p, f, <note>, s
        inputs = "p\nf\nMy Note\ns\n"
        result = runner.invoke(cli, ["audit", "-f", "testfw2", "-e", "json", "-o", str(out_file)], input=inputs)
        assert result.exit_code == 0
        assert "Passed : 1" in result.output
        assert "Failed : 1" in result.output
        assert "Skipped: 1" in result.output
        assert "Report exported to" in result.output

        # Verify export
        assert out_file.exists()
        with open(out_file) as f:
            out_data = json.load(f)
            assert out_data["score"] == 33.3
            assert out_data["results"][1]["status"] == "FAIL"
            assert out_data["results"][1]["notes"] == "My Note"

def test_audit_command_zero_items(runner, tmp_path):
    data = {"framework": "TEST", "items": []}
    fw_path = tmp_path / "testfw_empty.json"
    with open(fw_path, "w") as f:
        json.dump(data, f)

    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        result = runner.invoke(cli, ["audit", "-f", "testfw_empty"])
        assert result.exit_code == 0
        assert "Score  : 0%" in result.output

def test_audit_command_exports_csv_html(runner, tmp_path):
    data = {"framework": "TEST", "items": [{"id": "1", "title": "T1"}]}
    fw_path = tmp_path / "testfw_ex.json"
    with open(fw_path, "w") as f:
        json.dump(data, f)

    with patch("sat.FRAMEWORKS_DIR", tmp_path):
        out_csv = tmp_path / "out.csv"
        result1 = runner.invoke(cli, ["audit", "-f", "testfw_ex", "-e", "csv", "-o", str(out_csv)], input="p\n")
        assert result1.exit_code == 0
        assert out_csv.exists()

        out_html = tmp_path / "out.html"
        result2 = runner.invoke(cli, ["audit", "-f", "testfw_ex", "-e", "html", "-o", str(out_html)], input="p\n")
        assert result2.exit_code == 0
        assert out_html.exists()
