import json
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command_no_frameworks(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command_with_frameworks(monkeypatch, tmp_path):
    fw = tmp_path / "test.json"
    fw.write_text(json.dumps({"framework": "TestFW", "version": "1.0", "items": []}))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "test" in result.output
    assert "TestFW" in result.output
    assert "v1.0" in result.output

def test_audit_invalid_framework(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_audit_valid_framework_and_exports(monkeypatch, tmp_path):
    fw = tmp_path / "test.json"
    fw.write_text(json.dumps({
        "framework": "TestFW",
        "items": [
            {"id": "A1", "title": "Pass item"},
            {"id": "A2", "title": "Fail item"},
            {"id": "A3", "title": "Skip item"}
        ]
    }))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()

    json_out = tmp_path / "out.json"
    csv_out = tmp_path / "out.csv"
    html_out = tmp_path / "out.html"

    # Input:
    # A1: pass -> p
    # A2: fail -> f, notes -> mynote
    # A3: skip -> s
    inputs = "p\nf\nmynote\ns\n"

    # Test JSON export
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "json", "-o", str(json_out)], input=inputs)
    assert result.exit_code == 0
    assert json_out.exists()

    # Test CSV export
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "csv", "-o", str(csv_out)], input=inputs)
    assert result.exit_code == 0
    assert csv_out.exists()

    # Test HTML export
    result = runner.invoke(cli, ["audit", "-f", "test", "-e", "html", "-o", str(html_out)], input=inputs)
    assert result.exit_code == 0
    assert html_out.exists()

    # Assert output formatting
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_audit_empty_items(monkeypatch, tmp_path):
    fw = tmp_path / "test.json"
    fw.write_text(json.dumps({"framework": "TestFW", "items": []}))
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "test"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output

def test_audit_default_export_filename(monkeypatch, tmp_path):
    fw = tmp_path / "test.json"
    fw.write_text(json.dumps({"framework": "TestFW", "items": []}))
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # Run in the temp directory so the default file is created there
    import os
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        runner = CliRunner()
        result = runner.invoke(cli, ["audit", "-f", "test", "-e", "json"])
        assert result.exit_code == 0
        assert "Report exported to audit_test_" in result.output
    finally:
        os.chdir(old_cwd)
