import json
import pytest
from pathlib import Path
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    # Assuming standard frameworks exist in the dir
    assert "owasp" in result.output or "No frameworks found" in result.output

def test_list_no_frameworks(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_framework_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_interactive(runner, monkeypatch, tmp_path):
    # Setup mock framework
    fw_path = tmp_path / "testfw.json"
    data = {
        "framework": "TESTFW",
        "items": [
            {"id": "T1", "title": "Test 1", "risk": "HIGH"},
            {"id": "T2", "title": "Test 2", "risk": "MEDIUM"},
            {"id": "T3", "title": "Test 3", "risk": "LOW"}
        ]
    }
    fw_path.write_text(json.dumps(data))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # input:
    # 1. p (pass)
    # 2. f (fail) -> prompt for notes: "failed notes"
    # 3. s (skip)
    user_input = "p\nf\nfailed notes\ns\n"

    # Test JSON export
    out_json = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_json)], input=user_input)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

    assert out_json.exists()

    # Test CSV export
    out_csv = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_csv)], input=user_input)
    assert result.exit_code == 0
    assert out_csv.exists()

    # Test HTML export
    out_html = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input=user_input)
    assert result.exit_code == 0
    assert out_html.exists()
