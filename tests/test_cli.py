import json
import pytest
from click.testing import CliRunner
from sat import cli, FRAMEWORKS_DIR
from core.runner import get_available_frameworks, load_checklist
import tempfile
from pathlib import Path
from unittest.mock import patch
import os

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

@patch("sat.get_available_frameworks")
def test_list_command_empty(mock_list, runner):
    mock_list.return_value = []
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

@patch("click.prompt")
def test_audit_owasp(mock_prompt, runner, tmp_path):
    # Mock user input to just pass everything
    mock_prompt.return_value = "p"

    out_json = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json", "--output", str(out_json)])

    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output
    assert out_json.exists()

    with open(out_json) as f:
        data = json.load(f)
        assert data["score"] == 100.0

@patch("click.prompt")
def test_audit_fail_and_skip(mock_prompt, runner, tmp_path):
    # Mock inputs: first fail, second skip, rest pass
    prompt_responses = ["f", "some note", "s"] + ["p"] * 20
    mock_prompt.side_effect = prompt_responses

    out_csv = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv", "--output", str(out_csv)])

    assert result.exit_code == 0
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert out_csv.exists()

@patch("click.prompt")
def test_audit_export_html(mock_prompt, runner, tmp_path):
    mock_prompt.return_value = "p"
    out_html = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html", "--output", str(out_html)])
    assert result.exit_code == 0
    assert out_html.exists()

@patch("sat.load_checklist")
def test_audit_zero_items(mock_load, runner, tmp_path):
    mock_load.return_value = {"framework": "Empty", "items": []}
    result = runner.invoke(cli, ["audit", "--framework", "empty_fw"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

@patch("click.prompt")
def test_audit_default_export_names(mock_prompt, runner):
    # Use monkeypatch to run in a temporary directory so we don't leave files
    mock_prompt.return_value = "p"
    with tempfile.TemporaryDirectory() as tmp_dir:
        old_cwd = os.getcwd()
        try:
            os.chdir(tmp_dir)
            result_json = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json"])
            result_csv = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv"])
            result_html = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html"])

            assert result_json.exit_code == 0
            assert result_csv.exit_code == 0
            assert result_html.exit_code == 0

            files = os.listdir(tmp_dir)
            assert any(f.endswith(".json") for f in files)
            assert any(f.endswith(".csv") for f in files)
            assert any(f.endswith(".html") for f in files)
        finally:
            os.chdir(old_cwd)

@patch("click.prompt")
def test_audit_integration_all_frameworks(mock_prompt, runner):
    mock_prompt.return_value = "p"
    frameworks = ["owasp", "nist", "iso27001"]

    for fw in frameworks:
        result = runner.invoke(cli, ["audit", "--framework", fw])
        assert result.exit_code == 0
        assert "Score  : 100.0%" in result.output
        assert "Security Audit Toolkit v" in result.output
