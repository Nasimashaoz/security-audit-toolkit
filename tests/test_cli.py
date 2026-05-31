import pytest
from click.testing import CliRunner
import sat
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_help_command(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "audit  Run an interactive audit checklist" in result.output
    assert "list   List all available audit frameworks." in result.output

def test_list_command(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

def test_audit_command_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found." in result.output

def test_audit_command_success(runner):
    # OWASP has 10 items. Let's pass 5, fail 3, skip 2.
    # inputs: p, p, p, p, p, f, f, f, s, s
    # for each failure we must provide an optional note or just hit enter (empty string)

    inputs = "p\np\np\np\np\n" # 5 passes
    inputs += "f\nnote1\nf\nnote2\nf\n\n" # 3 fails, first two with notes, 3rd no note
    inputs += "s\ns\n" # 2 skips

    result = runner.invoke(cli, ["audit", "-f", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Security Audit Toolkit v1.0.0" in result.output
    assert "Framework : OWASP Top 10" in result.output
    assert "Passed : 5" in result.output
    assert "Failed : 3" in result.output
    assert "Skipped: 2" in result.output
    assert "Score  : 50.0%" in result.output

def test_audit_command_export(runner, tmp_path):
    out_file = tmp_path / "test_report.json"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert "Report exported to " in result.output
    assert str(out_file) in result.output
    assert out_file.exists()

def test_list_command_empty_frameworks(runner, monkeypatch, tmp_path):
    # simulate empty frameworks dir
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_command_export_csv_html(runner, tmp_path):
    # test other export formats
    out_file_csv = tmp_path / "test.csv"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", str(out_file_csv)], input=inputs)
    assert result.exit_code == 0
    assert out_file_csv.exists()

    out_file_html = tmp_path / "test.html"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", str(out_file_html)], input=inputs)
    assert result.exit_code == 0
    assert out_file_html.exists()
