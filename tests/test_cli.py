import pytest
from click.testing import CliRunner
import json
from sat import cli, list_frameworks, load_framework, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_no_args(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner, monkeypatch):
    # Mock list_frameworks and load_framework to avoid reading actual files
    monkeypatch.setattr("sat.list_frameworks", lambda: ["mock1", "mock2"])
    monkeypatch.setattr("sat.load_framework", lambda name: {"framework": f"Mock FW {name[-1]}", "version": "1.0"})

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "mock1" in result.output
    assert "Mock FW 1" in result.output
    assert "mock2" in result.output

def test_cli_list_empty(runner, monkeypatch):
    monkeypatch.setattr("sat.list_frameworks", lambda: [])
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_cli_audit_interactive(runner, monkeypatch, tmp_path):
    # Create a mock framework file
    mock_fw = tmp_path / "mock.json"
    mock_data = {
        "framework": "Mock Framework",
        "items": [
            {"id": "M1", "title": "Item 1", "risk": "HIGH"},
            {"id": "M2", "title": "Item 2", "risk": "MEDIUM"},
            {"id": "M3", "title": "Item 3"}
        ]
    }
    mock_fw.write_text(json.dumps(mock_data))

    # Override FRAMEWORKS_DIR to point to tmp_path
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    # Inputs:
    # Item 1: pass (p)
    # Item 2: fail (f), notes (Failed it)
    # Item 3: skip (s)
    user_input = "p\nf\nFailed it\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "mock"], input=user_input)

    assert result.exit_code == 0
    assert "Framework : Mock Framework" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_cli_audit_export(runner, monkeypatch, tmp_path):
    mock_fw = tmp_path / "mock.json"
    mock_data = {
        "framework": "Mock Framework",
        "items": [
            {"id": "M1", "title": "Item 1", "risk": "HIGH"}
        ]
    }
    mock_fw.write_text(json.dumps(mock_data))
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    # Test JSON export
    out_json = tmp_path / "out.json"
    result_json = runner.invoke(cli, ["audit", "-f", "mock", "-e", "json", "-o", str(out_json)], input="p\n")
    assert result_json.exit_code == 0
    assert out_json.exists()

    # Test CSV export
    out_csv = tmp_path / "out.csv"
    result_csv = runner.invoke(cli, ["audit", "-f", "mock", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result_csv.exit_code == 0
    assert out_csv.exists()

    # Test HTML export
    out_html = tmp_path / "out.html"
    result_html = runner.invoke(cli, ["audit", "-f", "mock", "-e", "html", "-o", str(out_html)], input="p\n")
    assert result_html.exit_code == 0
    assert out_html.exists()
