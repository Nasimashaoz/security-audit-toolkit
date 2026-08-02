import pytest
import os
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner, monkeypatch):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output

def test_list_command_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command_not_found(runner, monkeypatch, tmp_path):
    import json
    # write valid JSON to avoid JSONDecodeError but missing 'items' array
    with open(tmp_path / "test.json", "w") as f:
        json.dump({"framework": "test"}, f)

    # We want to test a real FileNotFoundError.
    # The runner.load_checklist only raises FileNotFoundError if the file doesn't exist.
    # So if `list` finds a file in `get_available_frameworks` but then `load_checklist` fails, it raises FileNotFoundError.
    # We can mock `runner.load_checklist` to raise it.
    def mock_load_checklist(dir, fw):
        raise FileNotFoundError(f"Framework '{fw}' not found.")

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    monkeypatch.setattr("core.runner.load_checklist", mock_load_checklist)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Framework 'test' not found." in result.output

def test_audit_not_found(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_audit_owasp_interactive(runner):
    # OWASP has 10 items. We'll pass 1, fail 1, skip 8.
    # p, f (with notes), and 8 s
    inputs = "p\nf\nMy Note\n" + "s\n" * 8
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 8" in result.output
    assert "Score  : 10.0%" in result.output

def test_audit_owasp_empty_items(runner, monkeypatch, tmp_path):
    import json
    data = {"framework": "test"}
    with open(tmp_path / "test.json", "w") as f:
        json.dump(data, f)
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "test"])
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output

def test_audit_exports(runner, tmp_path):
    inputs = "s\n" * 10
    json_out = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(json_out)], input=inputs)
    assert result.exit_code == 0
    assert json_out.exists()

    csv_out = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(csv_out)], input=inputs)
    assert result.exit_code == 0
    assert csv_out.exists()

    html_out = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(html_out)], input=inputs)
    assert result.exit_code == 0
    assert html_out.exists()
