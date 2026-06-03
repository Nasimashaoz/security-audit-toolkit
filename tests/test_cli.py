import os
import json
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list():
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_cli_list_empty(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_not_found():
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_cli_audit_owasp_pass(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.json"

    # OWASP has 10 items. We pass 5, fail 3, skip 2.
    inputs = "p\np\np\np\np\nf\nnote1\nf\nnote2\nf\nnote3\ns\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "json", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 5" in result.output
    assert "Failed : 3" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 50.0%" in result.output

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
        assert data["score"] == 50.0
        assert data["framework"] == "OWASP Top 10"

def test_cli_audit_export_csv(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.csv"

    inputs = "p\n" * 10

    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "csv", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_export_html(tmp_path):
    runner = CliRunner()
    out_file = tmp_path / "report.html"

    inputs = "p\n" * 10

    result = runner.invoke(cli, ["audit", "-f", "owasp", "--export", "html", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_no_items(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    fw_path = tmp_path / "empty.json"
    with open(fw_path, "w") as f:
        json.dump({"framework": "Empty Framework", "version": "1.0", "items": []}, f)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
