import pytest
import json
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_cli_list_no_frameworks(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_cli_audit_prompts_pass(runner, monkeypatch, tmp_path):
    data = {"framework": "Test", "items": [{"id": "1", "title": "T1", "risk": "LOW"}]}
    fw_file = tmp_path / "testfw.json"
    with open(fw_file, "w") as f:
        json.dump(data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "--framework", "testfw"], input="p\n")
    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output
    assert "Passed : 1" in result.output

def test_cli_audit_prompts_fail(runner, monkeypatch, tmp_path):
    data = {"framework": "Test", "items": [{"id": "1", "title": "T1", "risk": "LOW"}]}
    fw_file = tmp_path / "testfw.json"
    with open(fw_file, "w") as f:
        json.dump(data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "--framework", "testfw"], input="f\nbad note\n")
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output
    assert "Failed : 1" in result.output

def test_cli_audit_prompts_skip(runner, monkeypatch, tmp_path):
    data = {"framework": "Test", "items": [{"id": "1", "title": "T1", "risk": "LOW"}]}
    fw_file = tmp_path / "testfw.json"
    with open(fw_file, "w") as f:
        json.dump(data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "--framework", "testfw"], input="s\n")
    assert result.exit_code == 0
    assert "Skipped: 1" in result.output

def test_cli_audit_exports(runner, monkeypatch, tmp_path):
    data = {"framework": "Test", "items": [{"id": "1", "title": "T1", "risk": "LOW"}]}
    fw_file = tmp_path / "testfw.json"
    with open(fw_file, "w") as f:
        json.dump(data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # JSON
    json_out = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "json", "--output", str(json_out)], input="p\n")
    assert result.exit_code == 0
    assert json_out.exists()

    # CSV
    csv_out = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "csv", "--output", str(csv_out)], input="p\n")
    assert result.exit_code == 0
    assert csv_out.exists()

    # HTML
    html_out = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "html", "--output", str(html_out)], input="p\n")
    assert result.exit_code == 0
    assert html_out.exists()
