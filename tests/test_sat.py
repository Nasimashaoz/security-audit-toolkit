import pytest
import sys
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    # Assuming owasp, nist, iso27001 exist in frameworks/
    assert "owasp" in result.output

def test_list_frameworks_empty(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_owasp_interactive(runner):
    # OWASP has 10 items. We'll pass some, fail some, skip some.
    inputs = "p\nf\nnotes on failure\ns\np\np\np\np\np\np\np\n"
    result = runner.invoke(cli, ["audit", "--framework", "owasp"], input=inputs)
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Passed : 8" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score" in result.output

def test_audit_nist_interactive(runner):
    # NIST has multiple items. Pass all for simplicity, using 30 'p\n' safely.
    inputs = "p\n" * 30
    result = runner.invoke(cli, ["audit", "--framework", "nist"], input=inputs)
    assert result.exit_code == 0
    assert "Passed :" in result.output

def test_audit_iso27001_interactive(runner):
    # ISO27001 has multiple items. Skip all for simplicity, using 30 's\n'.
    inputs = "s\n" * 30
    result = runner.invoke(cli, ["audit", "--framework", "iso27001"], input=inputs)
    assert result.exit_code == 0
    assert "Skipped:" in result.output

def test_audit_exports(runner, tmp_path, monkeypatch):
    import sat
    # Override current directory to tmp_path for export output
    monkeypatch.chdir(tmp_path)

    # Just 1 pass input for owasp to get a quick run and export (the rest fall back to EOF/error or skip)
    # We provide exactly 10 inputs for owasp
    inputs = "p\n" * 10

    # JSON
    res_json = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json", "-o", "out.json"], input=inputs)
    assert res_json.exit_code == 0
    assert (tmp_path / "out.json").exists()

    # CSV
    res_csv = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "csv", "-o", "out.csv"], input=inputs)
    assert res_csv.exit_code == 0
    assert (tmp_path / "out.csv").exists()

    # HTML
    res_html = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "html", "-o", "out.html"], input=inputs)
    assert res_html.exit_code == 0
    assert (tmp_path / "out.html").exists()

def test_audit_exports_no_explicit_output(runner, tmp_path, monkeypatch):
    import sat
    monkeypatch.chdir(tmp_path)
    inputs = "p\n" * 10
    res = runner.invoke(cli, ["audit", "-f", "owasp", "-e", "json"], input=inputs)
    assert res.exit_code == 0
    # Should create audit_owasp_*.json
    files = list(tmp_path.glob("audit_owasp_*.json"))
    assert len(files) == 1

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output
