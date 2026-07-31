import json
import pytest
from pathlib import Path
from click.testing import CliRunner
from sat import cli, FRAMEWORKS_DIR

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    # check that we found some real frameworks
    assert "owasp" in result.output or "nist" in result.output

def test_list_frameworks_empty(runner, monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found(runner):
    result = runner.invoke(cli, ["audit", "-f", "non_existent_fw"])
    assert result.exit_code == 1
    assert "Framework 'non_existent_fw' not found" in result.output

def test_audit_run_and_export_json(runner, monkeypatch, tmp_path):
    # Setup a dummy framework file
    fw_name = "test_fw"
    fw_path = tmp_path / f"{fw_name}.json"
    fw_data = {
        "framework": "Test FW",
        "items": [
            {"id": "01", "title": "First"},
            {"id": "02", "title": "Second"},
            {"id": "03", "title": "Third"}
        ]
    }
    fw_path.write_text(json.dumps(fw_data))

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    # Run the audit command with 1 pass, 1 fail with notes, 1 skip. export to json
    out_file = tmp_path / "out.json"
    result = runner.invoke(
        cli,
        ["audit", "-f", fw_name, "-e", "json", "-o", str(out_file)],
        input="p\nf\nsome notes\ns\n"
    )

    assert result.exit_code == 0
    assert "Report exported to" in result.output
    assert "Score  : 33.3%" in result.output # 1 passed out of 3

    assert out_file.exists()
    with open(out_file) as f:
        export_data = json.load(f)
        assert export_data["score"] == 33.3
        assert export_data["results"][0]["status"] == "PASS"
        assert export_data["results"][1]["status"] == "FAIL"
        assert export_data["results"][1]["notes"] == "some notes"
        assert export_data["results"][2]["status"] == "SKIP"


def test_audit_run_and_export_csv(runner, monkeypatch, tmp_path):
    # Setup a dummy framework file
    fw_name = "test_fw_2"
    fw_path = tmp_path / f"{fw_name}.json"
    fw_data = {
        "framework": "Test FW 2",
        "items": [
            {"id": "01", "title": "First"}
        ]
    }
    fw_path.write_text(json.dumps(fw_data))

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    out_file = tmp_path / "out.csv"
    result = runner.invoke(
        cli,
        ["audit", "-f", fw_name, "-e", "csv", "-o", str(out_file)],
        input="p\n"
    )

    assert result.exit_code == 0
    assert out_file.exists()


def test_audit_run_and_export_html(runner, monkeypatch, tmp_path):
    # Setup a dummy framework file
    fw_name = "test_fw_3"
    fw_path = tmp_path / f"{fw_name}.json"
    fw_data = {
        "framework": "Test FW 3",
        "items": [
            {"id": "01", "title": "First"}
        ]
    }
    fw_path.write_text(json.dumps(fw_data))

    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    out_file = tmp_path / "out.html"
    result = runner.invoke(
        cli,
        ["audit", "-f", fw_name, "-e", "html", "-o", str(out_file)],
        input="p\n"
    )

    assert result.exit_code == 0
    assert out_file.exists()


def test_audit_run_no_items(runner, monkeypatch, tmp_path):
    # Setup a dummy framework file
    fw_name = "empty_fw"
    fw_path = tmp_path / f"{fw_name}.json"
    fw_data = {
        "framework": "Empty FW"
        # No items
    }
    fw_path.write_text(json.dumps(fw_data))
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "-f", fw_name])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output


def test_audit_run_default_export_name(runner, monkeypatch, tmp_path):
    # Setup a dummy framework file
    fw_name = "test_fw_def"
    fw_path = tmp_path / f"{fw_name}.json"
    fw_data = {
        "framework": "Test FW Def",
        "items": [{"id": "01", "title": "First"}]
    }
    fw_path.write_text(json.dumps(fw_data))
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "-f", fw_name, "-e", "json"], input="p\n")
    assert result.exit_code == 0

    # We should see that a default file was created
    assert "Report exported to audit_test_fw_def_" in result.output
    # Clean up generated default file in current dir
    for path in Path('.').glob('audit_test_fw_def_*.json'):
        path.unlink()
