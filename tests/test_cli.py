import pytest
from click.testing import CliRunner
from sat import cli
import json

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner, tmp_path, monkeypatch):
    # Mock framework directory to have isolated test data
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    (fw_dir / "test1.json").write_text('{"framework": "Test 1", "version": "1.0"}')

    # Monkeypatch the FRAMEWORKS_DIR in sat.py
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "test1" in result.output
    assert "Test 1" in result.output

def test_list_frameworks_empty(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_missing_framework(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["audit", "--framework", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found." in result.output

def test_audit_interactive_and_export(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()

    test_data = {
        "framework": "TESTFW",
        "items": [
            {"id": "1", "title": "First", "risk": "CRITICAL", "description": "1"},
            {"id": "2", "title": "Second", "risk": "HIGH", "description": "2"},
            {"id": "3", "title": "Third", "risk": "LOW", "description": "3"}
        ]
    }
    (fw_dir / "test.json").write_text(json.dumps(test_data))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    # We have 3 items. Let's answer:
    # 1. p (pass)
    # 2. f (fail) -> prompt for notes: "bad stuff"
    # 3. s (skip)
    user_inputs = "p\nf\nbad stuff\ns\n"
    export_file = tmp_path / "report.json"

    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "json", "--output", str(export_file)], input=user_inputs)

    assert result.exit_code == 0
    assert "TESTFW" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output
    assert "Report exported to" in result.output

    assert export_file.exists()
    data = json.loads(export_file.read_text())
    assert data["score"] == 33.3
    assert len(data["results"]) == 3

    assert data["results"][0]["status"] == "PASS"

    assert data["results"][1]["status"] == "FAIL"
    assert data["results"][1]["notes"] == "bad stuff"

    assert data["results"][2]["status"] == "SKIP"

def test_audit_export_csv_and_html(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    test_data = {"framework": "TESTFW", "items": [{"id": "1", "title": "T1"}]}
    (fw_dir / "test.json").write_text(json.dumps(test_data))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    # CSV Export
    csv_file = tmp_path / "out.csv"
    res_csv = runner.invoke(cli, ["audit", "-f", "test", "-e", "csv", "-o", str(csv_file)], input="p\n")
    assert res_csv.exit_code == 0
    assert csv_file.exists()

    # HTML Export
    html_file = tmp_path / "out.html"
    res_html = runner.invoke(cli, ["audit", "-f", "test", "-e", "html", "-o", str(html_file)], input="p\n")
    assert res_html.exit_code == 0
    assert html_file.exists()

def test_audit_no_items(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    test_data = {"framework": "TESTFW", "items": []}
    (fw_dir / "empty.json").write_text(json.dumps(test_data))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    result = runner.invoke(cli, ["audit", "-f", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0" in result.output

def test_audit_export_auto_filename(runner, tmp_path, monkeypatch):
    fw_dir = tmp_path / "frameworks"
    fw_dir.mkdir()
    test_data = {"framework": "TESTFW", "items": [{"id": "1", "title": "T1"}]}
    (fw_dir / "test.json").write_text(json.dumps(test_data))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", fw_dir)

    # Change CWD to tmp_path so the auto-generated file is written there
    with monkeypatch.context() as m:
        m.chdir(tmp_path)
        result = runner.invoke(cli, ["audit", "-f", "test", "-e", "json"], input="p\n")
        assert result.exit_code == 0

        # Check that a file like audit_test_*.json was created
        generated_files = list(tmp_path.glob("audit_test_*.json"))
        assert len(generated_files) == 1
