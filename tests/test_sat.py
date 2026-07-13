import json
import pytest
from pathlib import Path
from click.testing import CliRunner
import sat

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_list_frameworks_empty(monkeypatch, tmp_path):
    # Empty frameworks directory
    empty_dir = tmp_path / "empty_fw"
    empty_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", empty_dir)

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "-f", "non_existent"])
    assert result.exit_code == 1
    assert "Framework 'non_existent' not found" in result.output

def test_audit_interactive_pass(monkeypatch, tmp_path):
    # Create custom small framework to test audit
    test_dir = tmp_path / "fw"
    test_dir.mkdir()
    mock_data = {
        "framework": "TEST FW",
        "items": [
            {"id": "1", "title": "Test 1", "risk": "HIGH"},
            {"id": "2", "title": "Test 2", "risk": "LOW"}
        ]
    }
    with open(test_dir / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", test_dir)

    runner = CliRunner()
    # Pass, Pass
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw"], input="p\np\n")

    assert result.exit_code == 0
    assert "Passed : 2" in result.output
    assert "Failed : 0" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_interactive_fail(monkeypatch, tmp_path):
    test_dir = tmp_path / "fw"
    test_dir.mkdir()
    mock_data = {
        "framework": "TEST FW",
        "items": [
            {"id": "1", "title": "Test 1"},
            {"id": "2", "title": "Test 2"}
        ]
    }
    with open(test_dir / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", test_dir)

    runner = CliRunner()
    # Fail with note, Fail with note
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw"], input="f\nnote1\nf\nnote2\n")

    assert result.exit_code == 0
    assert "Failed : 2" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_interactive_skip(monkeypatch, tmp_path):
    test_dir = tmp_path / "fw"
    test_dir.mkdir()
    mock_data = {
        "framework": "TEST FW",
        "items": [
            {"id": "1", "title": "Test 1"}
        ]
    }
    with open(test_dir / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", test_dir)

    runner = CliRunner()
    # Skip
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw"], input="s\n")

    assert result.exit_code == 0
    assert "Skipped: 1" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_exports(monkeypatch, tmp_path):
    test_dir = tmp_path / "fw"
    test_dir.mkdir()
    mock_data = {
        "framework": "TEST FW",
        "items": [{"id": "1", "title": "Test 1"}]
    }
    with open(test_dir / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", test_dir)

    out_json = tmp_path / "out.json"
    out_csv = tmp_path / "out.csv"
    out_html = tmp_path / "out.html"

    runner = CliRunner()

    runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_json)], input="p\n")
    assert out_json.exists()

    runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert out_csv.exists()

    runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_html)], input="p\n")
    assert out_html.exists()

def test_audit_empty_items(monkeypatch, tmp_path):
    test_dir = tmp_path / "fw"
    test_dir.mkdir()
    mock_data = {
        "framework": "TEST FW"
        # No items
    }
    with open(test_dir / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", test_dir)

    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw"])

    assert result.exit_code == 0
    assert "Score  : 0" in result.output
