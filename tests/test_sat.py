import pytest
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(monkeypatch, tmp_path):
    # Setup dummy frameworks directory
    (tmp_path / "testfw.json").write_text('{"framework": "Test FW", "version": "1.0"}')
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "testfw" in result.output

def test_list_frameworks_empty(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_success(monkeypatch, tmp_path):
    import json
    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "T1", "title": "Test 1", "risk": "HIGH"},
            {"id": "T2", "title": "Test 2", "risk": "LOW"},
            {"id": "T3", "title": "Test 3", "risk": "MEDIUM"}
        ]
    }
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    # Inputs: p (pass), f (fail) -> notes, s (skip)
    result = runner.invoke(cli, ["audit", "-f", "testfw"], input="p\nf\nnotes here\ns\n")
    assert result.exit_code == 0
    assert "Test 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_audit_export(monkeypatch, tmp_path):
    import json
    import os
    fw_data = {
        "framework": "Test FW",
        "items": [{"id": "T1", "title": "Test 1", "risk": "HIGH"}]
    }
    (tmp_path / "testfw.json").write_text(json.dumps(fw_data))
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()

    # Test JSON export
    out_json = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_json)], input="p\n")
    assert result.exit_code == 0
    assert out_json.exists()

    # Test CSV export
    out_csv = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result.exit_code == 0
    assert out_csv.exists()

    # Test HTML export
    out_html = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result.exit_code == 0
    assert out_html.exists()
