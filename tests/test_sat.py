import json
import csv
import pytest
from pathlib import Path
from click.testing import CliRunner

from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner, monkeypatch, tmp_path):
    # Setup dummy frameworks directory
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    (fw_dir / "f1.json").write_text(json.dumps({"framework": "FW1", "version": "1.0"}))
    (fw_dir / "f2.json").write_text(json.dumps({"framework": "FW2", "version": "2.0"}))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "f1" in result.output
    assert "FW1" in result.output
    assert "f2" in result.output

def test_cli_list_empty(runner, monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_missing_framework_option(runner):
    result = runner.invoke(cli, ["audit"])
    assert result.exit_code == 2
    assert "Missing option" in result.output

def test_cli_audit_nonexistent_framework(runner, monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["audit", "--framework", "unknown"])
    assert result.exit_code == 1
    assert "not found" in result.output
    assert "Available" in result.output

def test_cli_audit_interactive(runner, monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    (fw_dir / "owasp.json").write_text(json.dumps({
        "framework": "OWASP Top 10",
        "items": [
            {"id": "A01", "title": "Access Control", "risk": "CRITICAL"},
            {"id": "A02", "title": "Crypto Failures", "risk": "HIGH"},
            {"id": "A03", "title": "Injection", "risk": "MEDIUM"},
            {"id": "A04", "title": "Design", "risk": "LOW"}
        ]
    }))
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    # 4 items: p (pass), f + note (fail), s (skip), other (skip fallback)
    inputs = "p\n" + "f\nbad stuff\n" + "s\n" + "x\n"

    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 25.0%" in result.output

def test_cli_audit_exports(runner, monkeypatch, tmp_path):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    (fw_dir / "test.json").write_text(json.dumps({
        "framework": "TEST",
        "items": [{"id": "T1", "title": "T1", "risk": "LOW"}]
    }))
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    # Test JSON export
    out_json = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "json", "-o", str(out_json)], input="p\n")
    assert result.exit_code == 0
    assert out_json.exists()
    assert json.loads(out_json.read_text())["score"] == 100.0

    # Test CSV export
    out_csv = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "csv", "-o", str(out_csv)], input="f\nnote\n")
    assert result.exit_code == 0
    assert out_csv.exists()
    assert "T1" in out_csv.read_text()

    # Test HTML export
    out_html = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "html", "-o", str(out_html)], input="s\n")
    assert result.exit_code == 0
    assert out_html.exists()
    assert "<html>" in out_html.read_text()
