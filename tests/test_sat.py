import pytest
from click.testing import CliRunner
import json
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
    # Assuming owasp is one of the built-in frameworks
    assert "owasp" in result.output

def test_list_frameworks_empty(runner, monkeypatch, tmp_path):
    # Mock FRAMEWORKS_DIR to an empty directory
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(runner):
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_audit_owasp_interactive(runner, tmp_path):
    out_file = tmp_path / "test_out.json"
    # Provide inputs for 10 items (mix of p, f, s)
    # The OWASP framework has 10 items.
    inputs = "p\nf\nnotes for fail\ns\np\np\np\np\np\np\np\n"

    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "json", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert "Audit Summary" in result.output
    assert out_file.exists()

    data = json.loads(out_file.read_text())
    assert data["framework"] == "OWASP Top 10"
    assert len(data["results"]) == 10

    # Check that our inputs were recorded correctly
    assert data["results"][0]["status"] == "PASS"
    assert data["results"][1]["status"] == "FAIL"
    assert data["results"][1]["notes"] == "notes for fail"
    assert data["results"][2]["status"] == "SKIP"

def test_audit_export_csv(runner, tmp_path):
    out_file = tmp_path / "test_out.csv"
    inputs = "p\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "csv", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_html(runner, tmp_path):
    out_file = tmp_path / "test_out.html"
    inputs = "s\n" * 10
    result = runner.invoke(cli, ["audit", "--framework", "owasp", "--export", "html", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert out_file.exists()
    html = out_file.read_text()
    assert "Security Audit Report" in html

def test_audit_empty_items(runner, monkeypatch, tmp_path):
    # Test a framework with 0 items to hit the `score = ... if items else 0.0` logic
    fw_file = tmp_path / "empty.json"
    fw_file.write_text(json.dumps({"framework": "Empty", "items": []}))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "--framework", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output
