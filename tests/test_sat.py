import pytest
from click.testing import CliRunner
import json
import sat
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def mock_frameworks(tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    owasp_data = {
        "framework": "OWASP Top 10",
        "version": "2021",
        "items": [
            {"id": "A01", "title": "Broken Access Control", "risk": "CRITICAL", "description": "Test"},
            {"id": "A02", "title": "Cryptographic Failures", "risk": "HIGH"},
            {"id": "A03", "title": "Injection", "risk": "MEDIUM"}
        ]
    }
    (tmp_path / "owasp.json").write_text(json.dumps(owasp_data))
    return tmp_path

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(runner, mock_frameworks):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "OWASP Top 10" in result.output

def test_list_command_empty(runner, tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(runner, mock_frameworks):
    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output
    assert "Available: owasp" in result.output

def test_audit_command(runner, mock_frameworks, tmp_path):
    out_json = tmp_path / "out.json"

    # 3 items: Pass, Fail (with note), Skip
    # Pass: 'p'
    # Fail: 'f', then note 'Needs fix'
    # Skip: 's'
    user_input = "p\nf\nNeeds fix\ns\n"

    result = runner.invoke(cli, [
        "audit", "-f", "owasp", "-e", "json", "-o", str(out_json)
    ], input=user_input)

    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

    assert out_json.exists()
    saved_data = json.loads(out_json.read_text())
    assert saved_data["score"] == 33.3
    assert len(saved_data["results"]) == 3
    assert saved_data["results"][0]["status"] == "PASS"
    assert saved_data["results"][1]["status"] == "FAIL"
    assert saved_data["results"][1]["notes"] == "Needs fix"
    assert saved_data["results"][2]["status"] == "SKIP"

def test_audit_command_export_csv(runner, mock_frameworks, tmp_path):
    out_csv = tmp_path / "out.csv"
    user_input = "p\np\np\n"
    result = runner.invoke(cli, [
        "audit", "-f", "owasp", "-e", "csv", "-o", str(out_csv)
    ], input=user_input)
    assert result.exit_code == 0
    assert out_csv.exists()
    assert "A01,Broken Access Control,CRITICAL,PASS" in out_csv.read_text()

def test_audit_command_export_html(runner, mock_frameworks, tmp_path):
    out_html = tmp_path / "out.html"
    user_input = "p\np\np\n"
    result = runner.invoke(cli, [
        "audit", "-f", "owasp", "-e", "html", "-o", str(out_html)
    ], input=user_input)
    assert result.exit_code == 0
    assert out_html.exists()
    assert "Security Audit Report" in out_html.read_text()
    assert "<td>A01</td>" in out_html.read_text()

def test_audit_command_no_items(runner, tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    (tmp_path / "empty.json").write_text(json.dumps({"framework": "Empty"}))

    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Passed : 0" in result.output
    assert "Score  : 0%" in result.output
