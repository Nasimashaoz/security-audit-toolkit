import pytest
import json
from click.testing import CliRunner
from sat import cli, FRAMEWORKS_DIR
from core import display
from rich.console import Console


@pytest.fixture(autouse=True)
def capture_rich_console(monkeypatch):
    # Ensure rich prints to plain text for testing assertions
    test_console = Console()
    monkeypatch.setattr(display, "console", test_console)
    import sat
    monkeypatch.setattr(sat, "console", test_console)
    # Return the console so tests can use it if they want, but CliRunner output usually handles it if properly configured
    yield test_console


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output


def test_list_frameworks(monkeypatch, tmp_path):
    runner = CliRunner()

    # Test with no frameworks
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

    # Test with mock framework
    fw_path = tmp_path / "mockfw.json"
    fw_path.write_text(json.dumps({"framework": "Mock FW", "version": "1.0", "items": []}))

    result2 = runner.invoke(cli, ["list"])
    assert result2.exit_code == 0
    assert "mockfw" in result2.output
    assert "Mock FW" in result2.output
    assert "v1.0" in result2.output


def test_audit_missing_framework(monkeypatch, tmp_path):
    runner = CliRunner()
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    # sys.exit(1) is called on not found
    assert result.exit_code == 1
    assert "not found" in result.output


def test_audit_interactive_and_export(monkeypatch, tmp_path):
    runner = CliRunner()

    # Create mock framework
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "test_fw.json"
    fw_data = {
        "framework": "Test Interactive",
        "items": [
            {"id": "A1", "title": "Pass Test", "risk": "LOW"},
            {"id": "A2", "title": "Fail Test", "risk": "HIGH"},
            {"id": "A3", "title": "Skip Test", "risk": "MEDIUM"}
        ]
    }
    fw_path.write_text(json.dumps(fw_data))

    # Input: p (pass), f (fail) -> note (bad config), s (skip)
    user_input = "p\nf\nbad config\ns\n"

    out_json = tmp_path / "out.json"

    result = runner.invoke(cli, ["audit", "-f", "test_fw", "--export", "json", "--output", str(out_json)], input=user_input)
    assert result.exit_code == 0

    # Check console output
    assert "Test Interactive" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output
    assert "Report exported" in result.output

    # Check exported JSON
    assert out_json.exists()
    data = json.loads(out_json.read_text())
    assert data["framework"] == "TEST_FW" or data["framework"] == "Test Interactive" # upper case fallback vs real
    assert data["score"] == 33.3

    results = data["results"]
    assert results[0]["status"] == "PASS"

    assert results[1]["status"] == "FAIL"
    assert results[1]["notes"] == "bad config"

    assert results[2]["status"] == "SKIP"

def test_audit_export_csv_and_html(monkeypatch, tmp_path):
    runner = CliRunner()
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "mini.json"
    fw_path.write_text(json.dumps({"items": [{"id": "1", "title": "1"}]}))

    user_input = "p\n"

    out_csv = tmp_path / "out.csv"
    result_csv = runner.invoke(cli, ["audit", "-f", "mini", "-e", "csv", "-o", str(out_csv)], input=user_input)
    assert result_csv.exit_code == 0
    assert out_csv.exists()

    out_html = tmp_path / "out.html"
    result_html = runner.invoke(cli, ["audit", "-f", "mini", "-e", "html", "-o", str(out_html)], input=user_input)
    assert result_html.exit_code == 0
    assert out_html.exists()
