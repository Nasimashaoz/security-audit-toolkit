import os
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output


def test_cli_list(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    (tmp_path / "mockfw.json").write_text('{"framework": "Mock Framework", "version": "1.0", "items": []}')

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "Mock Framework" in result.output


def test_cli_list_no_frameworks(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output


def test_cli_audit_not_found(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "unknown"])
    assert result.exit_code == 1
    assert "Framework 'unknown' not found" in result.output


def test_cli_audit_interactive(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    # 3 items to test p, f, s
    fw_content = '''{
        "framework": "Interactive Test",
        "items": [
            {"id": "1", "title": "First", "risk": "LOW"},
            {"id": "2", "title": "Second", "risk": "MEDIUM"},
            {"id": "3", "title": "Third", "risk": "HIGH"}
        ]
    }'''
    (tmp_path / "interact.json").write_text(fw_content)

    runner = CliRunner()
    # pass, fail with notes, skip
    result = runner.invoke(cli, ["audit", "-f", "interact"], input="p\nf\nFailing note\ns\n")
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output


def test_cli_audit_exports(monkeypatch, tmp_path):
    monkeypatch.setattr("sat.FRAMEWORKS_DIR", tmp_path)
    fw_content = '''{
        "framework": "Export Test",
        "items": [
            {"id": "1", "title": "First"}
        ]
    }'''
    (tmp_path / "exportfw.json").write_text(fw_content)

    runner = CliRunner()

    # JSON
    json_out = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "exportfw", "-e", "json", "-o", str(json_out)], input="p\n")
    assert result.exit_code == 0
    assert json_out.exists()

    # CSV
    csv_out = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "exportfw", "-e", "csv", "-o", str(csv_out)], input="p\n")
    assert result.exit_code == 0
    assert csv_out.exists()

    # HTML
    html_out = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "exportfw", "-e", "html", "-o", str(html_out)], input="p\n")
    assert result.exit_code == 0
    assert html_out.exists()
