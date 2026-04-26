import pytest
from click.testing import CliRunner
import json
from pathlib import Path
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_list_command(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output

def test_audit_owasp_no_export(runner):
    # Pass inputs for 10 items in owasp: pass all
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output
    assert "Passed : 10" in result.output

def test_audit_nist_fail_with_notes(runner):
    # Pass inputs for 10 items in nist
    inputs = "f\nmy note\n" + "p\n" * 9
    result = runner.invoke(cli, ["audit", "--framework", "nist"], input=inputs)
    assert result.exit_code == 0
    assert "Failed : 1" in result.output
    assert "Passed : 9" in result.output

def test_audit_export_json(runner, tmp_path):
    out_file = tmp_path / "out.json"
    # Pass inputs for 10 items in iso27001
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "iso27001", "-e", "json", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "ISO 27001"
        assert len(data["results"]) == 10
        assert data["score"] == 0

def test_audit_export_csv(runner, tmp_path):
    out_file = tmp_path / "out.csv"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    with open(out_file) as f:
        lines = f.readlines()
        assert len(lines) == 11 # 1 header + 10 items

def test_audit_export_html(runner, tmp_path):
    out_file = tmp_path / "out.html"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()
        assert "<html>" in content

def test_audit_invalid_framework(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output
