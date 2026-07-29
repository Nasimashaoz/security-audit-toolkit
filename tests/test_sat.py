import json
import pytest
from pathlib import Path
from click.testing import CliRunner
import sat

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def mock_frameworks(tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    fw = tmp_path / "testfw.json"
    fw.write_text(json.dumps({
        "framework": "Test FW",
        "version": "1.0",
        "items": [
            {"id": "1", "title": "test1", "risk": "HIGH", "description": "d1"},
            {"id": "2", "title": "test2"}
        ]
    }))

    empty_fw = tmp_path / "empty.json"
    empty_fw.write_text(json.dumps({
        "framework": "Empty FW"
    }))

    return tmp_path

def test_cli_base(runner):
    result = runner.invoke(sat.cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner, mock_frameworks):
    result = runner.invoke(sat.list)
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "empty" in result.output
    assert "testfw" in result.output

def test_list_frameworks_empty(runner, tmp_path, monkeypatch):
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(sat.list)
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(runner, mock_frameworks):
    result = runner.invoke(sat.audit, ["--framework", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found." in result.output

def test_audit_pass_fail_skip(runner, mock_frameworks, tmp_path):
    out_file = tmp_path / "out.json"
    # p for test1, f for test2, then notes
    inputs = "p\nf\nbad\n"
    result = runner.invoke(sat.audit, ["-f", "testfw", "-e", "json", "-o", str(out_file)], input=inputs)

    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Score  : 50.0%" in result.output

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["score"] == 50.0
    assert data["results"][0]["status"] == "PASS"
    assert data["results"][1]["status"] == "FAIL"
    assert data["results"][1]["notes"] == "bad"

def test_audit_empty_items(runner, mock_frameworks):
    result = runner.invoke(sat.audit, ["-f", "empty"])
    assert result.exit_code == 0
    assert "Items     : 0" in result.output
    assert "Score  : 0%" in result.output

def test_audit_skip(runner, mock_frameworks):
    inputs = "s\ns\n"
    result = runner.invoke(sat.audit, ["-f", "testfw"], input=inputs)
    assert result.exit_code == 0
    assert "Skipped: 2" in result.output

def test_audit_exports(runner, mock_frameworks, tmp_path):
    inputs = "p\np\n"

    # Test csv
    csv_file = tmp_path / "out.csv"
    res = runner.invoke(sat.audit, ["-f", "testfw", "-e", "csv", "-o", str(csv_file)], input=inputs)
    assert res.exit_code == 0
    assert csv_file.exists()

    # Test html
    html_file = tmp_path / "out.html"
    res = runner.invoke(sat.audit, ["-f", "testfw", "-e", "html", "-o", str(html_file)], input=inputs)
    assert res.exit_code == 0
    assert html_file.exists()

    # Test default output file name
    res = runner.invoke(sat.audit, ["-f", "testfw", "-e", "json"], input=inputs)
    assert res.exit_code == 0
    assert "Report exported to audit_testfw" in res.output
