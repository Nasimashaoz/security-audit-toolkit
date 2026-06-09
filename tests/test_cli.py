import json
from pathlib import Path
from click.testing import CliRunner
import pytest
import sat


@pytest.fixture
def runner():
    return CliRunner()


@pytest.fixture
def mock_frameworks(tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    fw1 = {"framework": "FW1", "version": "1.0", "items": [
        {"id": "1", "title": "T1", "risk": "LOW"}
    ]}
    (tmp_path / "fw1.json").write_text(json.dumps(fw1))

    fw2 = {"framework": "FW2", "items": [
        {"id": "2", "title": "T2"}
    ]}
    (tmp_path / "fw2.json").write_text(json.dumps(fw2))

    return tmp_path


def test_cli_help(runner):
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output


def test_list_frameworks(runner, mock_frameworks):
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "FW1" in result.output
    assert "v1.0" in result.output
    assert "FW2" in result.output
    assert "vN/A" in result.output


def test_list_frameworks_empty(runner, tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output


def test_audit_framework_not_found(runner, mock_frameworks):
    result = runner.invoke(sat.cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output
    assert "fw1" in result.output


def test_audit_pass_fail_skip(runner, mock_frameworks, tmp_path):
    # FW2 has 1 item
    result = runner.invoke(sat.cli, ["audit", "-f", "fw2"], input="p\n")
    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output

    result = runner.invoke(sat.cli, ["audit", "-f", "fw2"], input="f\nnotes\n")
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output

    result = runner.invoke(sat.cli, ["audit", "-f", "fw2"], input="s\n")
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output


def test_audit_export_json(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "out.json"
    result = runner.invoke(sat.cli, ["audit", "-f", "fw1", "-e", "json", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert "Report exported to" in result.output
    assert out_file.exists()


def test_audit_export_csv(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "out.csv"
    result = runner.invoke(sat.cli, ["audit", "-f", "fw1", "-e", "csv", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert "Report exported to" in result.output
    assert out_file.exists()


def test_audit_export_html(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "out.html"
    result = runner.invoke(sat.cli, ["audit", "-f", "fw1", "-e", "html", "-o", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert "Report exported to" in result.output
    assert out_file.exists()


def test_audit_export_default_name(runner, mock_frameworks, tmp_path, monkeypatch):
    import os
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(sat.cli, ["audit", "-f", "fw1", "-e", "json"], input="p\n")
    assert result.exit_code == 0
    assert "Report exported to" in result.output

    exported_files = list(tmp_path.glob("audit_fw1_*.json"))
    assert len(exported_files) == 1

def test_audit_empty_items(runner, tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_empty = {"framework": "Empty"}
    (tmp_path / "empty.json").write_text(json.dumps(fw_empty))

    result = runner.invoke(sat.cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
