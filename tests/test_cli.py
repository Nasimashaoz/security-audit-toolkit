import os
import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli

def test_list_command():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_list_command_no_frameworks(tmp_path, monkeypatch):
    from sat import FRAMEWORKS_DIR
    # Mocking frameworks_dir
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command_skip_invalid_files(tmp_path, monkeypatch):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    # create valid file
    with open(tmp_path / "valid.json", "w") as f:
        json.dump({"framework": "valid", "items": []}, f)
    # create missing file link (get_available_frameworks gets stems but load fails)
    # this happens if a file doesn't actually exist during load or something
    # Actually, let's create a symlink to nowhere, or just mock load_checklist
    def mock_load(dir, fw):
        if fw == "invalid":
            raise FileNotFoundError()
        return {"framework": "valid", "items": []}
    monkeypatch.setattr("sat.load_checklist", mock_load)
    monkeypatch.setattr("sat.get_available_frameworks", lambda x: ["valid", "invalid"])

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "valid" in result.output
    assert "invalid" not in result.output

def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_audit_success_owasp():
    runner = CliRunner()
    # Provide 's' for skip for all 10 items
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="s\n" * 10)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Skipped: 10" in result.output

def test_audit_success_nist():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "nist"], input="p\n" * 10)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output

def test_audit_success_iso27001():
    runner = CliRunner()
    # input 1 fail (with note), 9 skips
    inputs = "f\nnote1\n" + "s\n" * 9
    result = runner.invoke(cli, ["audit", "-f", "iso27001"], input=inputs)
    assert result.exit_code == 0
    assert "Failed : 1" in result.output
    assert "Skipped: 9" in result.output

def test_audit_export_json(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input="s\n" * 10)
    assert result.exit_code == 0
    assert out_file.exists()

    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "OWASP Top 10"
        assert len(data["results"]) == 10

def test_audit_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input="s\n" * 10)
    assert result.exit_code == 0
    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()
        assert "id,title,risk,status,notes" in content

def test_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input="s\n" * 10)
    assert result.exit_code == 0
    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()
        assert "<!DOCTYPE html>" in content
