import json
from pathlib import Path
from click.testing import CliRunner
import sat


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output


def test_list_command():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output


def test_list_command_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output


def test_audit_missing_framework():
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output


def test_audit_owasp_interactive():
    runner = CliRunner()
    # Provide 'p' (pass) for all 10 OWASP items
    inputs = "p\n" * 10
    result = runner.invoke(sat.cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Score  : 100.0%" in result.output


def test_audit_nist_interactive_fail_and_skip():
    runner = CliRunner()
    # 1 fail with notes, 1 skip, 8 pass
    inputs = "f\nFailed notes\ns\n" + "p\n" * 8
    result = runner.invoke(sat.cli, ["audit", "-f", "nist"], input=inputs)
    assert result.exit_code == 0
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Passed : 8" in result.output
    assert "Score  : 80.0%" in result.output


def test_audit_iso27001_export_json(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.json"
    inputs = "s\n" * 10
    result = runner.invoke(sat.cli, ["audit", "-f", "iso27001", "-e", "json", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert "Report exported" in result.output
    assert out_file.exists()

    with open(out_file) as f:
        data = json.load(f)
        assert data["score"] == 0.0
        assert data["framework"] == "ISO 27001"
        assert len(data["results"]) == 10


def test_audit_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.csv"
    inputs = "p\n" * 10
    result = runner.invoke(sat.cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()


def test_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "out.html"
    inputs = "p\n" * 10
    result = runner.invoke(sat.cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()


def test_audit_no_items_framework(monkeypatch, tmp_path):
    fw_path = tmp_path / "empty.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Empty"}, f)

    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(sat.cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
