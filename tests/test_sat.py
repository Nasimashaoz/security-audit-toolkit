import json
import pytest
from click.testing import CliRunner
from sat import cli
import sat
from pathlib import Path


@pytest.fixture
def runner():
    return CliRunner()


def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output


def test_list_command_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output


def test_list_command_with_frameworks(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "TESTFW", "version": "1.0"}, f)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "testfw" in result.output
    assert "TESTFW" in result.output
    assert "1.0" in result.output


def test_audit_missing_framework(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output


def test_audit_success(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    data = {
        "framework": "TESTFW",
        "items": [
            {"id": "1", "title": "PassItem", "risk": "LOW"},
            {"id": "2", "title": "FailItem", "risk": "HIGH"},
            {"id": "3", "title": "SkipItem", "risk": "MEDIUM"}
        ]
    }
    with open(fw_path, "w") as f:
        json.dump(data, f)

    # Inputs: pass, fail, (notes), skip
    user_input = "p\nf\nbad notes\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "testfw"], input=user_input)
    assert result.exit_code == 0
    assert "TESTFW" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output


def test_audit_export_json(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    data = {"framework": "TESTFW", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    out_file = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_file)])

    assert result.exit_code == 0
    assert out_file.exists()


def test_audit_export_csv(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    data = {"framework": "TESTFW", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    out_file = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_file)])

    assert result.exit_code == 0
    assert out_file.exists()


def test_audit_export_html(runner, monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    data = {"framework": "TESTFW", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_file)])

    assert result.exit_code == 0
    assert out_file.exists()
