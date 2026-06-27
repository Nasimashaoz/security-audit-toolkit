import pytest
import os
import json
from click.testing import CliRunner
from sat import cli, list, audit, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    # Assuming there's at least owasp.json
    assert "owasp" in result.output

def test_list_frameworks_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_framework_not_found(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_owasp_interactive(runner, tmp_path):
    # OWASP has 10 items. Let's pass 5, fail 3, skip 2
    # p, p, p, p, p, f (with note), f (with note), f (with note), s, s
    inputs = "p\np\np\np\np\nf\nnote1\nf\nnote2\nf\nnote3\ns\ns\n"
    export_file = tmp_path / "out.json"
    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp", "--export", "json", "--output", str(export_file)],
        input=inputs
    )
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 5" in result.output
    assert "Failed : 3" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 50.0%" in result.output

    # Check export
    assert export_file.exists()
    with open(export_file) as f:
        data = json.load(f)
    assert data["score"] == 50.0

def test_audit_owasp_interactive_export_csv(runner, tmp_path):
    inputs = "p\n" * 10
    export_file = tmp_path / "out.csv"
    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp", "--export", "csv", "--output", str(export_file)],
        input=inputs
    )
    assert result.exit_code == 0
    assert export_file.exists()

def test_audit_owasp_interactive_export_html(runner, tmp_path):
    inputs = "p\n" * 10
    export_file = tmp_path / "out.html"
    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp", "--export", "html", "--output", str(export_file)],
        input=inputs
    )
    assert result.exit_code == 0
    assert export_file.exists()

def test_audit_with_empty_items(runner, monkeypatch, tmp_path):
    dummy_fw = tmp_path / "empty.json"
    with open(dummy_fw, "w") as f:
        json.dump({"framework": "EMPTY", "items": []}, f)

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "--framework", "empty"])
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Score  : 0%" in result.output
