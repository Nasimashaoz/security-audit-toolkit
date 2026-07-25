import json
import pytest
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(monkeypatch):
    import sat
    monkeypatch.setattr(sat, "list_frameworks", lambda: ["test_fw"])
    monkeypatch.setattr(sat, "load_framework", lambda fw: {"framework": "Test Framework", "version": "1.0"})

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "test_fw" in result.output
    assert "Test Framework" in result.output

def test_list_frameworks_empty(monkeypatch):
    import sat
    monkeypatch.setattr(sat, "list_frameworks", lambda: [])

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_framework(monkeypatch, tmp_path):
    import sat
    test_data = {
        "framework": "TEST FW",
        "items": [
            {"id": "1", "title": "Test1", "risk": "HIGH"},
            {"id": "2", "title": "Test2"},
            {"id": "3", "title": "Test3"}
        ]
    }
    monkeypatch.setattr(sat, "load_framework", lambda fw: test_data)

    runner = CliRunner()

    # Simulating passing first, failing second (with notes), skipping third
    inputs = "p\nf\nbad notes\ns\n"

    result = runner.invoke(cli, ["audit", "--framework", "test_fw"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_audit_export(monkeypatch, tmp_path):
    import sat
    test_data = {
        "framework": "TEST FW",
        "items": [
            {"id": "1", "title": "Test1", "risk": "HIGH"}
        ]
    }
    monkeypatch.setattr(sat, "load_framework", lambda fw: test_data)

    json_out = tmp_path / "test.json"
    csv_out = tmp_path / "test.csv"
    html_out = tmp_path / "test.html"

    runner = CliRunner()

    # Test JSON export
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "json", "-o", str(json_out)], input="p\n")
    assert result.exit_code == 0
    assert json_out.exists()

    # Test CSV export
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "csv", "-o", str(csv_out)], input="p\n")
    assert result.exit_code == 0
    assert csv_out.exists()

    # Test HTML export
    result = runner.invoke(cli, ["audit", "-f", "test_fw", "-e", "html", "-o", str(html_out)], input="p\n")
    assert result.exit_code == 0
    assert html_out.exists()

def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_empty_items(monkeypatch):
    import sat
    test_data = {
        "framework": "TEST FW",
        "items": []
    }
    monkeypatch.setattr(sat, "load_framework", lambda fw: test_data)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "test_fw"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
