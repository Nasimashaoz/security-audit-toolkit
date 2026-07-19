import pytest
import json
from click.testing import CliRunner
from sat import cli, load_framework, list_frameworks

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def mock_frameworks(tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    owasp_data = {
        "framework": "OWASP",
        "version": "2021",
        "items": [
            {"id": "A01", "title": "Access Control", "risk": "CRITICAL"},
            {"id": "A02", "title": "Crypto Failures", "risk": "HIGH"}
        ]
    }
    (fw_dir / "owasp.json").write_text(json.dumps(owasp_data))

    empty_fw_data = {"framework": "EMPTY", "items": []}
    (fw_dir / "empty.json").write_text(json.dumps(empty_fw_data))

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", fw_dir)
    return fw_dir

def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_load_framework_success(mock_frameworks):
    data = load_framework("owasp")
    assert data["framework"] == "OWASP"

def test_load_framework_not_found(mock_frameworks, monkeypatch):
    import sys

    class SysExitCaught(Exception):
        pass

    def mock_exit(code):
        raise SysExitCaught(code)

    monkeypatch.setattr(sys, "exit", mock_exit)

    with pytest.raises(SysExitCaught):
        load_framework("missing")

def test_list_command_with_frameworks(runner, mock_frameworks):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "owasp" in result.output
    assert "OWASP (v2021)" in result.output

def test_list_command_empty(runner, tmp_path, monkeypatch):
    empty_dir = tmp_path / "empty_fws"
    empty_dir.mkdir()
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", empty_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command(runner, mock_frameworks, tmp_path):
    # Test skipping one, failing one
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="s\nf\nbad crypto\n")
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_command_all_pass(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="p\np\n")
    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output

def test_audit_command_empty_framework(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

def test_audit_command_export_json(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input="p\np\n")
    assert result.exit_code == 0
    assert out_file.exists()

    data = json.loads(out_file.read_text())
    assert data["score"] == 100.0

def test_audit_command_export_csv(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input="p\np\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_command_export_html(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input="p\np\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_command_export_default_filename(runner, mock_frameworks, tmp_path, monkeypatch):
    import os
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json"], input="p\np\n")
    assert result.exit_code == 0

    # Check if any file starting with audit_owasp_ exists
    files = list(tmp_path.glob("audit_owasp_*.json"))
    assert len(files) == 1
