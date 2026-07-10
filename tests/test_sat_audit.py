from click.testing import CliRunner
import pytest
import os
import json
from sat import cli, console

@pytest.fixture
def mock_load_framework(monkeypatch):
    def _mock_load(name):
        return {
            "framework": "Test FW",
            "items": [
                {"id": "1", "title": "First", "risk": "HIGH"},
                {"id": "2", "title": "Second", "risk": "MEDIUM"},
                {"id": "3", "title": "Third"}
            ]
        }
    monkeypatch.setattr("sat.load_framework", _mock_load)

def test_audit_missing_framework(monkeypatch, tmp_path):
    runner = CliRunner()
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_audit_interactive(mock_load_framework):
    runner = CliRunner()

    # inputs:
    # 1. p (pass)
    # 2. f (fail) -> prompt for notes -> 'Need to fix this'
    # 3. s (skip)
    inputs = "p\nf\nNeed to fix this\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "test"], input=inputs)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_audit_empty_items(monkeypatch):
    runner = CliRunner()

    def _mock_load_empty(name):
        return {"framework": "Empty FW"}
    monkeypatch.setattr("sat.load_framework", _mock_load_empty)

    result = runner.invoke(cli, ["audit", "-f", "test"])
    assert result.exit_code == 0
    assert "Score  : 0" in result.output

def test_audit_export_json(mock_load_framework, tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.json"

    inputs = "p\np\np\n" # pass all
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "json", "-o", str(out_file)], input=inputs)

    assert result.exit_code == 0
    assert out_file.exists()

    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "Test FW"
    assert data["score"] == 100.0

def test_audit_export_csv(mock_load_framework, tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.csv"

    inputs = "p\np\np\n" # pass all
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "csv", "-o", str(out_file)], input=inputs)

    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_html(mock_load_framework, tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.html"

    inputs = "p\np\np\n" # pass all
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "html", "-o", str(out_file)], input=inputs)

    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_no_output_file(mock_load_framework):
    runner = CliRunner()

    inputs = "p\np\np\n"
    # Execute in a specific directory to find the generated file
    with runner.isolated_filesystem():
        result = runner.invoke(cli, ["audit", "-f", "test", "-e", "json"], input=inputs)
        assert result.exit_code == 0
        assert "Report exported to" in result.output

        # Check if any json file starting with audit_ was created
        files = [f for f in os.listdir() if f.startswith("audit_") and f.endswith(".json")]
        assert len(files) == 1
