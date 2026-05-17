import json
import csv
from pathlib import Path
from click.testing import CliRunner
import pytest
from sat import cli, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_list_command_with_frameworks(runner):
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output

def test_list_command_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command_not_found(runner):
    result = runner.invoke(cli, ['audit', '--framework', 'nonexistent'])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_audit_command_pass_all(runner):
    # Run the audit command with 10 'p' inputs for the 10 items in owasp
    inputs = "\n".join(["p"] * 10)
    result = runner.invoke(cli, ['audit', '--framework', 'owasp'], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 0" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_command_fail_and_skip(runner):
    # Inputs: fail 1 item (with note), skip 1 item, pass remaining 8 items
    inputs = "f\nFailed note\ns\n" + "\n".join(["p"] * 8)
    result = runner.invoke(cli, ['audit', '--framework', 'owasp'], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 8" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 80.0%" in result.output

def test_audit_export_json(runner, tmp_path):
    out_file = tmp_path / "out.json"
    inputs = "\n".join(["p"] * 10)
    result = runner.invoke(cli, ['audit', '--framework', 'owasp', '--export', 'json', '--output', str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "OWASP Top 10"
    assert data["score"] == 100.0
    assert len(data["results"]) == 10

def test_audit_export_csv(runner, tmp_path):
    out_file = tmp_path / "out.csv"
    inputs = "\n".join(["p"] * 10)
    result = runner.invoke(cli, ['audit', '--framework', 'owasp', '--export', 'csv', '--output', str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    text = out_file.read_text()
    assert "id,title,risk,status,notes" in text

def test_audit_export_html(runner, tmp_path):
    out_file = tmp_path / "out.html"
    inputs = "\n".join(["p"] * 10)
    result = runner.invoke(cli, ['audit', '--framework', 'owasp', '--export', 'html', '--output', str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    text = out_file.read_text()
    assert "<title>Audit Report</title>" in text

def test_audit_no_items(runner, monkeypatch, tmp_path):
    empty_fw = tmp_path / "empty.json"
    empty_fw.write_text(json.dumps({"framework": "Empty Framework", "version": "1.0", "items": []}))
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ['audit', '--framework', 'empty'])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
