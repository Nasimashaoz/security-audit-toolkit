import sys
import pytest
from unittest.mock import patch
from click.testing import CliRunner
import sat

@pytest.fixture
def runner():
    return CliRunner()

def test_missing_dependencies():
    with patch.dict(sys.modules, {'click': None}):
        with pytest.raises(SystemExit) as e:
            import sat as sat_reloaded
            import importlib
            importlib.reload(sat_reloaded)
        assert e.value.code == 1

def test_base_command(runner):
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner):
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output
    assert "iso27001" in result.output

@patch("sat.list_frameworks")
def test_list_command_empty(mock_list, runner):
    mock_list.return_value = []
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_owasp_json(runner, tmp_path):
    output_file = tmp_path / "report.json"
    result = runner.invoke(
        sat.cli,
        ["audit", "--framework", "owasp", "-e", "json", "-o", str(output_file)],
        input="p\n" * 10
    )
    assert result.exit_code == 0
    assert output_file.exists()
    assert "Report exported" in result.output

def test_audit_iso27001_csv(runner, tmp_path):
    output_file = tmp_path / "report.csv"
    result = runner.invoke(
        sat.cli,
        ["audit", "--framework", "iso27001", "-e", "csv", "-o", str(output_file)],
        input="f\nnotes_here\n" * 14
    )
    assert result.exit_code == 0
    assert output_file.exists()

def test_audit_nist_html(runner, tmp_path):
    output_file = tmp_path / "report.html"
    result = runner.invoke(
        sat.cli,
        ["audit", "--framework", "nist", "-e", "html", "-o", str(output_file)],
        input="s\n" * 18
    )
    assert result.exit_code == 0
    assert output_file.exists()

def test_audit_missing_framework(runner):
    result = runner.invoke(sat.cli, ["audit", "--framework", "missing_fw"])
    assert result.exit_code == 1
    assert "Framework 'missing_fw' not found" in result.output
