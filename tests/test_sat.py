import json
import csv
import pytest
from pathlib import Path
from click.testing import CliRunner
import sat
from core import runner

@pytest.fixture
def runner_cli():
    return CliRunner()

def test_cli_help(runner_cli):
    result = runner_cli.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner_cli):
    result = runner_cli.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_cli_list_empty(runner_cli, monkeypatch):
    monkeypatch.setattr(runner, "get_available_frameworks", lambda x: [])
    result = runner_cli.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_owasp_json(runner_cli, tmp_path):
    out_file = tmp_path / "out.json"
    result = runner_cli.invoke(sat.cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input="p\n" * 10)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert out_file.exists()

    data = json.loads(out_file.read_text())
    assert data["score"] == 100.0

def test_cli_audit_nist_csv(runner_cli, tmp_path):
    out_file = tmp_path / "out.csv"
    result = runner_cli.invoke(sat.cli, ["audit", "-f", "nist", "-e", "csv", "-o", str(out_file)], input="p\n" * 10)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert out_file.exists()

    with open(out_file, newline="") as f:
        rows = list(csv.DictReader(f))
        assert len(rows) == 10
        assert rows[0]["status"] == "PASS"

def test_cli_audit_iso27001_html(runner_cli, tmp_path):
    out_file = tmp_path / "out.html"
    result = runner_cli.invoke(sat.cli, ["audit", "-f", "iso27001", "-e", "html", "-o", str(out_file)], input="f\nnotes\n" * 10)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert out_file.exists()

    content = out_file.read_text()
    assert "ISO 27001" in content
    assert "0.0%" in content

def test_cli_audit_skip_and_empty(runner_cli, monkeypatch):
    # Test skipping items
    result = runner_cli.invoke(sat.cli, ["audit", "-f", "owasp"], input="s\n" * 10)
    assert result.exit_code == 0
    assert "Skipped: 10" in result.output

    # Test empty items checklist
    monkeypatch.setattr(runner, "load_checklist", lambda d, f: {"framework": "Empty", "items": []})
    result = runner_cli.invoke(sat.cli, ["audit", "-f", "owasp"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

def test_load_framework_not_found(runner_cli):
    result = runner_cli.invoke(sat.cli, ["audit", "-f", "invalid_framework"])
    assert result.exit_code == 1
    assert "Framework 'invalid_framework' not found." in result.output
