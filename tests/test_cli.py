import pytest
from click.testing import CliRunner
from sat import cli
import sat
from pathlib import Path
import json
from unittest.mock import patch, MagicMock

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def mock_frameworks(tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    owasp_data = {
        "framework": "OWASP Top 10",
        "version": "2021",
        "items": [
            {"id": "A01", "title": "Broken Access Control", "risk": "CRITICAL", "description": "desc1"},
            {"id": "A02", "title": "Cryptographic Failures", "risk": "HIGH", "description": "desc2"}
        ]
    }
    with open(fw_dir / "owasp.json", "w") as f:
        json.dump(owasp_data, f)

    empty_data = {
        "framework": "Empty FW"
    }
    with open(fw_dir / "empty.json", "w") as f:
        json.dump(empty_data, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)
    return fw_dir

def test_cli_group(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner, mock_frameworks):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "OWASP Top 10" in result.output

def test_list_command_empty(runner, tmp_path, monkeypatch):
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", empty_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command_not_found(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "--framework", "missing"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_command_success(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input="p\nf\nnotes here\n")
    assert result.exit_code == 0
    assert "OWASP Top 10" in result.output
    assert "Items     : 2" in result.output
    assert "Score  : 50.0%" in result.output

def test_audit_command_skip(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input="s\ns\n")
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output

def test_audit_command_empty_framework(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "--framework", "empty"])
    assert result.exit_code == 0
    assert "Items     : 0" in result.output
    assert "Score  : 0%" in result.output

@patch("sat.export_json")
@patch("sat.export_csv")
@patch("sat.export_html")
def test_audit_exports(mock_html, mock_csv, mock_json, runner, mock_frameworks):
    # JSON
    res_json = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", "out.json"], input="p\np\n")
    assert res_json.exit_code == 0
    mock_json.assert_called_once()

    # CSV
    res_csv = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", "out.csv"], input="p\np\n")
    assert res_csv.exit_code == 0
    mock_csv.assert_called_once()

    # HTML
    res_html = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html"], input="p\np\n")
    assert res_html.exit_code == 0
    mock_html.assert_called_once()
