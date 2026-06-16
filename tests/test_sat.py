import pytest
from click.testing import CliRunner
import json
import sat
from pathlib import Path

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base(runner):
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner, monkeypatch, tmp_path):
    # Mock frameworks directory
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    (tmp_path / "f1.json").write_text('{"framework": "F1", "version": "1.0"}')

    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "F1 (v1.0)" in result.output

def test_list_command_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(sat.cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_audit_success(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # Create mock framework
    data = {
        "framework": "TEST_FW",
        "items": [
            {"id": "1", "title": "T1", "risk": "LOW"},
            {"id": "2", "title": "T2", "risk": "HIGH"},
            {"id": "3", "title": "T3", "risk": "MEDIUM"}
        ]
    }
    (tmp_path / "testfw.json").write_text(json.dumps(data))

    # Provide inputs: p (pass), f + notes (fail), s (skip)
    inputs = "p\nf\nbad config\ns\n"

    # Test json export
    out_file = tmp_path / "out.json"
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_file)], input=inputs)

    assert result.exit_code == 0
    assert out_file.exists()

    # Test csv export
    out_file_csv = tmp_path / "out.csv"
    result_csv = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_file_csv)], input=inputs)
    assert result_csv.exit_code == 0
    assert out_file_csv.exists()

    # Test html export
    out_file_html = tmp_path / "out.html"
    result_html = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_file_html)], input=inputs)
    assert result_html.exit_code == 0
    assert out_file_html.exists()

def test_audit_empty_items(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    (tmp_path / "empty.json").write_text('{"framework": "EMPTY"}')
    result = runner.invoke(sat.cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
