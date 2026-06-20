import json
from pathlib import Path
from click.testing import CliRunner
import pytest
from sat import cli, load_framework

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def mock_frameworks(monkeypatch, tmp_path):
    # Create mock frameworks directory
    (tmp_path / "mock1.json").write_text(json.dumps({
        "framework": "Mock1", "version": "1.0", "items": [
            {"id": "M1", "title": "T1", "risk": "HIGH", "description": "D1"}
        ]
    }))
    (tmp_path / "mock2.json").write_text(json.dumps({
        "items": [
            {"id": "M2", "title": "T2"}
        ]
    }))

    # Mock FRAMEWORKS_DIR in sat
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    return tmp_path

def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner, mock_frameworks):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "mock1" in result.output
    assert "Mock1" in result.output
    assert "mock2" in result.output
    assert "mock2" in result.output # falls back to stem filename if framework key missing

def test_list_frameworks_empty(runner, tmp_path, monkeypatch):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_audit_interactive(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "-f", "mock1"], input="p\n")
    assert result.exit_code == 0
    assert "Framework : Mock1" in result.output
    assert "Items     : 1" in result.output
    assert "Passed : 1" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_interactive_fail_and_skip(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "-f", "mock2"], input="f\nnotes\n")
    assert result.exit_code == 0
    assert "Failed : 1" in result.output

    result2 = runner.invoke(cli, ["audit", "-f", "mock2"], input="s\n")
    assert result2.exit_code == 0
    assert "Skipped: 1" in result2.output

def test_audit_export(runner, mock_frameworks, tmp_path, monkeypatch):
    import os
    monkeypatch.chdir(tmp_path)

    # JSON
    res_json = runner.invoke(cli, ["audit", "-f", "mock1", "-e", "json", "-o", "out.json"], input="p\n")
    assert res_json.exit_code == 0
    assert Path("out.json").exists()

    # CSV
    res_csv = runner.invoke(cli, ["audit", "-f", "mock1", "-e", "csv", "-o", "out.csv"], input="p\n")
    assert res_csv.exit_code == 0
    assert Path("out.csv").exists()

    # HTML
    res_html = runner.invoke(cli, ["audit", "-f", "mock1", "-e", "html", "-o", "out.html"], input="p\n")
    assert res_html.exit_code == 0
    assert Path("out.html").exists()

def test_audit_export_default_filename(runner, mock_frameworks, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "mock1", "-e", "json"], input="p\n")
    assert result.exit_code == 0
    files = list(tmp_path.glob("audit_mock1_*.json"))
    assert len(files) == 1
