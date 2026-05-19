import pytest
import os
import json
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

def test_list_command(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_list_empty_frameworks(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "-f", "does_not_exist"])
    assert result.exit_code == 1
    assert "Framework 'does_not_exist' not found" in result.output

def test_audit_interactive_prompts(runner, monkeypatch, tmp_path):
    # Create a small mock framework
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "mockfw.json"
    fw_data = {
        "framework": "Mock Framework",
        "items": [
            {"id": "M1", "title": "Item 1", "risk": "HIGH"},
            {"id": "M2", "title": "Item 2", "risk": "CRITICAL"},
            {"id": "M3", "title": "Item 3", "risk": "LOW"}
        ]
    }
    with open(fw_path, "w") as f:
        json.dump(fw_data, f)

    # Input:
    # 1. p (pass)
    # 2. f (fail), then notes ("this is bad")
    # 3. s (skip)
    result = runner.invoke(cli, ["audit", "-f", "mockfw"], input="p\nf\nthis is bad\ns\n")
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_audit_export_json(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "mockfw.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Mock", "items": [{"id": "1", "title": "T1"}]}, f)

    out_path = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "mockfw", "--export", "json", "--output", str(out_path)], input="p\n")
    assert result.exit_code == 0
    assert out_path.exists()

    with open(out_path) as f:
        data = json.load(f)
        assert data["results"][0]["status"] == "PASS"

def test_audit_export_csv(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "mockfw.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Mock", "items": [{"id": "1", "title": "T1"}]}, f)

    out_path = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "mockfw", "--export", "csv", "--output", str(out_path)], input="p\n")
    assert result.exit_code == 0
    assert out_path.exists()

    with open(out_path) as f:
        assert "PASS" in f.read()

def test_audit_export_html(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "mockfw.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Mock", "items": [{"id": "1", "title": "T1"}]}, f)

    out_path = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "mockfw", "--export", "html", "--output", str(out_path)], input="f\nnotes\n")
    assert result.exit_code == 0
    assert out_path.exists()

    with open(out_path) as f:
        content = f.read()
        assert "FAIL" in content
        assert "notes" in content
