import json
import pytest
from click.testing import CliRunner
from sat import cli
from pathlib import Path
from datetime import datetime

def test_cli_list():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_cli_list_empty(monkeypatch, tmp_path):
    runner = CliRunner()
    # Mock FRAMEWORKS_DIR to empty dir
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_not_found():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_cli_audit_owasp_all_skip():
    runner = CliRunner()
    # 10 items in owasp, skipping all
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output

def test_cli_audit_pass_fail_skip():
    runner = CliRunner()
    # 10 items: 5 pass, 3 fail (with notes), 2 skip
    inputs = "p\n" * 5 + "f\nnote1\nf\nnote2\nf\nnote3\n" + "s\n" * 2
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 5" in result.output
    assert "Failed : 3" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 50.0%" in result.output

def test_cli_audit_export_json(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.json"
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "json", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "OWASP Top 10"
        assert len(data["results"]) == 10

def test_cli_audit_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.csv"
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "csv", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "test.html"
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "html", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_export_default_name(monkeypatch, tmp_path):
    runner = CliRunner()
    import sat
    monkeypatch.chdir(tmp_path)
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "json"], input=inputs)
    assert result.exit_code == 0

    # Check if file was created matching pattern audit_owasp_*.json
    files = list(tmp_path.glob("audit_owasp_*.json"))
    assert len(files) == 1

def test_cli_audit_empty_items(monkeypatch, tmp_path):
    runner = CliRunner()
    import sat
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    file_path = frameworks_dir / "empty.json"
    with open(file_path, "w") as f:
        json.dump({"framework": "Empty", "items": []}, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)
    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Items     : 0" in result.output
    assert "Score  : 0%" in result.output
