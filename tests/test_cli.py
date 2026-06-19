import pytest
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_command(monkeypatch):
    runner = CliRunner()

    # Mock to return some frameworks
    def mock_get_available_frameworks(path):
        return ["owasp", "nist"]

    monkeypatch.setattr("sat.get_available_frameworks", mock_get_available_frameworks)

    # We also need to mock load_checklist so it doesn't fail when trying to read 'owasp.json'
    def mock_load_checklist(path, fw):
        if fw == "owasp":
            return {"framework": "OWASP", "version": "2021"}
        elif fw == "nist":
            return {"framework": "NIST SP 800-53", "version": "Rev 5"}
        raise FileNotFoundError()  # pragma: no cover

    monkeypatch.setattr("sat.load_checklist", mock_load_checklist)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "owasp" in result.output
    assert "nist" in result.output

def test_list_command_empty(monkeypatch):
    runner = CliRunner()

    def mock_get_available_frameworks(path):
        return []

    monkeypatch.setattr("sat.get_available_frameworks", mock_get_available_frameworks)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_list_command_file_not_found_on_load(monkeypatch):
    runner = CliRunner()

    def mock_get_available_frameworks(path):
        return ["missing"]

    monkeypatch.setattr("sat.get_available_frameworks", mock_get_available_frameworks)

    def mock_load_checklist(path, fw):
        raise FileNotFoundError()

    monkeypatch.setattr("sat.load_checklist", mock_load_checklist)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "missing" not in result.output # because it passes on FileNotFoundError

def test_audit_command_not_found(monkeypatch):
    runner = CliRunner()

    def mock_load_checklist(path, fw):
        raise FileNotFoundError()

    monkeypatch.setattr("sat.load_checklist", mock_load_checklist)

    def mock_get_available_frameworks(path):
        return ["owasp"]

    monkeypatch.setattr("sat.get_available_frameworks", mock_get_available_frameworks)

    result = runner.invoke(cli, ["audit", "--framework", "unknown"])
    assert result.exit_code == 1
    assert "Framework 'unknown' not found." in result.output

def test_audit_command_interactive(monkeypatch, tmp_path):
    runner = CliRunner()

    def mock_load_checklist(path, fw):
        return {
            "framework": "TEST",
            "items": [
                {"id": "A1", "title": "Pass Item"},
                {"id": "A2", "title": "Fail Item"},
                {"id": "A3", "title": "Skip Item"}
            ]
        }

    monkeypatch.setattr("sat.load_checklist", mock_load_checklist)

    # inputs: p (pass), f (fail) -> note (oops), s (skip)
    inputs = "p\nf\noops\ns\n"

    out_file = tmp_path / "out.json"

    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "json", "--output", str(out_file)], input=inputs)
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert out_file.exists()

def test_audit_command_export_csv(monkeypatch, tmp_path):
    runner = CliRunner()

    def mock_load_checklist(path, fw):
        return {"framework": "TEST", "items": [{"id": "A1", "title": "Pass Item"}]}

    monkeypatch.setattr("sat.load_checklist", mock_load_checklist)

    out_file = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "csv", "--output", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_command_export_html(monkeypatch, tmp_path):
    runner = CliRunner()

    def mock_load_checklist(path, fw):
        return {"framework": "TEST", "items": [{"id": "A1", "title": "Pass Item"}]}

    monkeypatch.setattr("sat.load_checklist", mock_load_checklist)

    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "html", "--output", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_command_export_default_filename(monkeypatch, tmp_path):
    runner = CliRunner()

    def mock_load_checklist(path, fw):
        return {"framework": "TEST", "items": [{"id": "A1", "title": "Pass Item"}]}

    monkeypatch.setattr("sat.load_checklist", mock_load_checklist)

    # we need to chdir to tmp_path so the file is created there
    import os
    orig_dir = os.getcwd()
    os.chdir(tmp_path)
    try:
        result = runner.invoke(cli, ["audit", "--framework", "test", "--export", "json"], input="p\n")
        assert result.exit_code == 0
        files = list(tmp_path.glob("audit_test_*.json"))
        assert len(files) == 1
    finally:
        os.chdir(orig_dir)
