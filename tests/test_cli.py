import pytest
import os
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Run structured security audit checklists" in result.output

def test_cli_list(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_cli_list_no_frameworks(runner, tmp_path, monkeypatch):
    import sat
    # Mock FRAMEWORKS_DIR to empty dir
    empty_dir = tmp_path / "empty_frameworks"
    empty_dir.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", empty_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_cli_audit_owasp_interactive(runner, tmp_path):
    # OWASP has 10 items. Let's pass 5, fail 3, skip 2.
    inputs = "p\n" * 5 + "f\nbad stuff\n" * 3 + "s\n" * 2
    out_file = tmp_path / "report.json"

    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp", "--export", "json", "--output", str(out_file)],
        input=inputs
    )

    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert "Passed : 5" in result.output
    assert "Failed : 3" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 50.0%" in result.output
    assert out_file.exists()

def test_cli_audit_export_csv_and_html(runner, tmp_path):
    inputs = "p\n" * 10
    csv_file = tmp_path / "report.csv"
    html_file = tmp_path / "report.html"

    runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv", "--output", str(csv_file)], input=inputs)
    assert csv_file.exists()

    runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html", "--output", str(html_file)], input=inputs)
    assert html_file.exists()

def test_cli_audit_export_without_output(runner, tmp_path, monkeypatch):
    # Change current working directory to tmp_path so the file is created there
    monkeypatch.chdir(tmp_path)
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json"], input=inputs)
    assert result.exit_code == 0

    # Check if a file named audit_owasp_*.json was created
    files = list(tmp_path.glob("audit_owasp_*.json"))
    assert len(files) == 1
