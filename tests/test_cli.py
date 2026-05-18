import pytest
import json
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_list(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_cli_list_no_frameworks(runner, monkeypatch):
    import sat
    monkeypatch.setattr(sat, "get_available_frameworks", lambda x: [])
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "missing_framework"])
    assert result.exit_code == 1
    assert "Framework 'missing_framework' not found." in result.output

def test_cli_audit_success(runner, tmp_path):
    # For audit, we need to mock interactive prompts
    # Let's say owasp has 10 items. We provide inputs:
    # 1 pass, 1 fail with notes, 1 skip, and the rest pass
    inputs = "p\nf\nnotes\ns\n" + "p\n" * 7
    out_file = tmp_path / "test_out.json"

    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Framework :" in result.output
    assert "Report exported to" in result.output

    # Verify export
    data = json.loads(out_file.read_text())
    assert data["framework"] == "OWASP Top 10"
    assert data["score"] == 80.0

    # 1 passed, 1 failed, 1 skipped, 7 passed = 8 passed total

def test_cli_audit_csv_export(runner, tmp_path):
    inputs = "p\n" * 10
    out_file = tmp_path / "test_out.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_html_export(runner, tmp_path):
    inputs = "p\n" * 10
    out_file = tmp_path / "test_out.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_default_export_names(runner, tmp_path, monkeypatch):
    import os
    # Change working dir to tmp_path so the file is created there
    monkeypatch.chdir(tmp_path)
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json"], input=inputs)
    assert result.exit_code == 0

    # Check if a file starting with audit_owasp_... was created
    files = list(tmp_path.glob("audit_owasp_*.json"))
    assert len(files) == 1

def test_cli_audit_empty_items(runner, monkeypatch, tmp_path):
    # Create a dummy framework with empty items
    fw_path = tmp_path / "empty.json"
    fw_path.write_text(json.dumps({"framework": "EMPTY", "items": []}))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
