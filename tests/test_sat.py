import pytest
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_list_command_no_frameworks(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_owasp_json(runner, tmp_path):
    output_file = tmp_path / "test_owasp.json"
    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp", "--export", "json", "--output", str(output_file)],
        input="p\np\nf\nnotes\ns\np\np\np\np\np\np\n" # 10 items
    )
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert output_file.exists()

def test_audit_nist_csv(runner, tmp_path):
    output_file = tmp_path / "test_nist.csv"
    inputs = "p\n" * 20
    result = runner.invoke(
        cli,
        ["audit", "--framework", "nist", "--export", "csv", "--output", str(output_file)],
        input=inputs
    )
    assert result.exit_code == 0
    assert output_file.exists()

def test_audit_iso_html(runner, tmp_path):
    output_file = tmp_path / "test_iso.html"
    inputs = "s\n" * 150 # lots of skip
    result = runner.invoke(
        cli,
        ["audit", "--framework", "iso27001", "--export", "html", "--output", str(output_file)],
        input=inputs
    )
    assert result.exit_code == 0
    assert output_file.exists()

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_no_export(runner):
    result = runner.invoke(
        cli,
        ["audit", "--framework", "owasp"],
        input="p\n" * 10
    )
    assert result.exit_code == 0
    assert "Score" in result.output
