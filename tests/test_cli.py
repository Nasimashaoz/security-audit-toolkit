import pytest
from click.testing import CliRunner
import json
import sat

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_list(runner, tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    (tmp_path / "test1.json").write_text(json.dumps({"framework": "TEST1", "version": "1.0"}))
    (tmp_path / "test2.json").write_text(json.dumps({"framework": "TEST2"}))

    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "test1" in result.output
    assert "TEST1" in result.output
    assert "v1.0" in result.output
    assert "test2" in result.output
    assert "TEST2" in result.output
    assert "vN/A" in result.output

def test_cli_list_empty(runner, tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(sat.cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

@pytest.fixture
def test_framework_path(tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw_path = tmp_path / "testfw.json"
    data = {
        "framework": "TESTFW",
        "items": [
            {"id": "T01", "title": "Test 1", "risk": "HIGH", "description": "D1"},
            {"id": "T02", "title": "Test 2", "risk": "MEDIUM", "description": "D2"},
            {"id": "T03", "title": "Test 3", "risk": "LOW", "description": "D3"}
        ]
    }
    fw_path.write_text(json.dumps(data))
    return tmp_path

def test_cli_audit(runner, test_framework_path):
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw"], input="p\nf\nnotes here\ns\n")
    assert result.exit_code == 0
    assert "TESTFW" in result.output
    assert "Items     : 3" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_cli_audit_export_json(runner, test_framework_path, tmp_path):
    out_file = tmp_path / "out.json"
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_file)], input="p\np\np\n")
    assert result.exit_code == 0
    assert out_file.exists()

    data = json.loads(out_file.read_text())
    assert data["framework"] == "TESTFW"
    assert data["score"] == 100.0
    assert len(data["results"]) == 3

def test_cli_audit_export_csv(runner, test_framework_path, tmp_path):
    out_file = tmp_path / "out.csv"
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_file)], input="s\ns\ns\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_export_html(runner, test_framework_path, tmp_path):
    out_file = tmp_path / "out.html"
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_file)], input="f\nn1\nf\nn2\nf\nn3\n")
    assert result.exit_code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert "TESTFW" in content
    assert "n1" in content

def test_cli_audit_framework_not_found(runner, test_framework_path):
    result = runner.invoke(sat.cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_cli_audit_default_output(runner, test_framework_path, monkeypatch, tmp_path):
    import os
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(sat.cli, ["audit", "-f", "testfw", "-e", "json"], input="p\np\np\n")
    assert result.exit_code == 0
    assert "Report exported to audit_testfw_" in result.output

def test_cli_base_help(runner):
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Commands:" in result.output
