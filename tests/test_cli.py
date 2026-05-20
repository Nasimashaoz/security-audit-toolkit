from click.testing import CliRunner
import json
import os
import sat
from sat import cli

def test_list_command():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output

def test_list_command_no_frameworks(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command_file_not_found(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    # create a bad fw file to trigger FileNotFoundError
    (tmp_path / "bad.json").touch()
    def mock_load_checklist(*args):
        raise FileNotFoundError()
    monkeypatch.setattr(sat, "load_checklist", mock_load_checklist)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output

def test_audit_owasp_pass_all(tmp_path):
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input="p\n" * 10)
    assert result.exit_code == 0
    assert "Passed : 10" in result.output
    assert "Score  : 100.0%" in result.output

def test_audit_owasp_fail_with_notes():
    runner = CliRunner()
    # 1 fail with note, 9 skip
    input_str = "f\nMy note\n" + "s\n" * 9
    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=input_str)
    assert result.exit_code == 0
    assert "Failed : 1" in result.output
    assert "Skipped: 9" in result.output
    assert "Score  : 0.0%" in result.output

def test_audit_not_found():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "not_a_framework"])
    assert result.exit_code == 1
    assert "Framework 'not_a_framework' not found." in result.output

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

def test_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input="s\n" * 10)
    assert result.exit_code == 0
    assert out_file.exists()
