import pytest
import os
import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_list(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    # Assuming frameworks from the repo
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_cli_audit_owasp_skip_all(runner):
    # Pass 's' repeatedly for skipping
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Framework : OWASP Top 10" in result.output
    assert "Score  : 0.0%" in result.output
    assert "Skipped: 10" in result.output

def test_cli_audit_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_cli_audit_export_json(runner, tmp_path):
    output_file = tmp_path / "test_out.json"
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(output_file)], input=inputs)
    assert result.exit_code == 0
    assert output_file.exists()

    with open(output_file) as f:
        data = json.load(f)
    assert data["framework"] == "OWASP Top 10"
    assert len(data["results"]) == 10

def test_cli_audit_pass_fail(runner, tmp_path):
    # Test pass and fail mechanics using a dummy framework file to control input prompts
    frameworks_dir = Path("frameworks")
    test_json = frameworks_dir / "testfw.json"
    test_json.write_text(json.dumps({
        "framework": "Test FW",
        "items": [
            {"id": "T1", "title": "Test 1"},
            {"id": "T2", "title": "Test 2"}
        ]
    }))

    try:
        inputs = "p\nf\nfailure note\n"
        result = runner.invoke(cli, ["audit", "-f", "testfw"], input=inputs)
        assert result.exit_code == 0
        assert "Passed : 1" in result.output
        assert "Failed : 1" in result.output
        assert "Score  : 50.0%" in result.output
    finally:
        test_json.unlink()
