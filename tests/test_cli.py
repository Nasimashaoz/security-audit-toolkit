import os
import tempfile
from pathlib import Path
from click.testing import CliRunner
import pytest
from unittest.mock import patch

from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ['--help'])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner):
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output

def test_cli_list_no_frameworks(runner):
    with patch('sat.runner.get_available_frameworks', return_value=[]):
        result = runner.invoke(cli, ['list'])
        assert result.exit_code == 0
        assert "No frameworks found" in result.output

def test_cli_audit_missing_framework(runner):
    result = runner.invoke(cli, ['audit', '-f', 'nonexistent'])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_cli_audit_owasp_skip_all(runner):
    # OWASP has 10 items. Sending 's' 10 times.
    inputs = "\n".join(["s"] * 10)
    result = runner.invoke(cli, ['audit', '-f', 'owasp'], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 10" in result.output
    assert "Score  : 0.0%" in result.output

def test_cli_audit_owasp_pass_some(runner):
    # Pass 5, skip 5.
    inputs = "\n".join(["p"] * 5 + ["s"] * 5)
    result = runner.invoke(cli, ['audit', '-f', 'owasp'], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 5" in result.output
    assert "Failed : 0" in result.output
    assert "Skipped: 5" in result.output
    assert "Score  : 50.0%" in result.output

def test_cli_audit_owasp_fail_some(runner):
    # Fail 1 (with note), Pass 9
    inputs = "f\nNote about failure\n" + "\n".join(["p"] * 9)
    result = runner.invoke(cli, ['audit', '-f', 'owasp'], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 9" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 0" in result.output
    assert "Score  : 90.0%" in result.output

def test_cli_audit_export_json(runner):
    inputs = "\n".join(["s"] * 10)
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        out_file = tf.name
    try:
        result = runner.invoke(cli, ['audit', '-f', 'owasp', '-e', 'json', '-o', out_file], input=inputs)
        assert result.exit_code == 0
        assert "Report exported" in result.output
        assert os.path.exists(out_file)
        with open(out_file, "r") as f:
            content = f.read()
            assert "OWASP" in content
    finally:
        os.remove(out_file)

def test_cli_audit_export_csv(runner):
    inputs = "\n".join(["s"] * 10)
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
        out_file = tf.name
    try:
        result = runner.invoke(cli, ['audit', '-f', 'owasp', '-e', 'csv', '-o', out_file], input=inputs)
        assert result.exit_code == 0
        assert "Report exported" in result.output
        assert os.path.exists(out_file)
        with open(out_file, "r") as f:
            content = f.read()
            assert "id,title,risk,status,notes" in content
    finally:
        os.remove(out_file)

def test_cli_audit_export_html(runner):
    inputs = "\n".join(["s"] * 10)
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as tf:
        out_file = tf.name
    try:
        result = runner.invoke(cli, ['audit', '-f', 'owasp', '-e', 'html', '-o', out_file], input=inputs)
        assert result.exit_code == 0
        assert "Report exported" in result.output
        assert os.path.exists(out_file)
        with open(out_file, "r") as f:
            content = f.read()
            assert "<!DOCTYPE html>" in content
    finally:
        os.remove(out_file)

def test_cli_audit_export_no_output_file(runner):
    # Should use default file name based on framework and timestamp
    inputs = "\n".join(["s"] * 10)

    # We will mock datetime to get a predictable output filename
    # Or just check that it exported
    result = runner.invoke(cli, ['audit', '-f', 'owasp', '-e', 'json'], input=inputs)
    assert result.exit_code == 0
    assert "Report exported to audit_owasp_" in result.output

    # find the file and remove it
    import glob
    for f in glob.glob("audit_owasp_*.json"):
        os.remove(f)

def test_cli_audit_with_empty_items(runner):
    # Provide a framework with no items
    mock_data = {"framework": "EmptyFW", "items": []}
    with patch('sat.runner.load_checklist', return_value=mock_data):
        result = runner.invoke(cli, ['audit', '-f', 'emptyfw'])
        assert result.exit_code == 0
        assert "Passed : 0" in result.output
        assert "Score  : 0" in result.output
