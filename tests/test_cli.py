import pytest
from click.testing import CliRunner
from sat import cli

def test_cli_base_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list_frameworks(monkeypatch):
    runner = CliRunner()
    # Mock get_available_frameworks to return dummy
    import sat
    monkeypatch.setattr(sat, "get_available_frameworks", lambda x: ["testfw"])
    monkeypatch.setattr(sat, "load_checklist", lambda x, y: {"framework": "Test Framework", "version": "1.0"})

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "testfw" in result.output
    assert "Test Framework" in result.output

def test_cli_list_no_frameworks(monkeypatch):
    runner = CliRunner()
    import sat
    monkeypatch.setattr(sat, "get_available_frameworks", lambda x: [])

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_list_file_not_found(monkeypatch):
    runner = CliRunner()
    import sat
    monkeypatch.setattr(sat, "get_available_frameworks", lambda x: ["testfw"])
    def mock_load(path, name):
        raise FileNotFoundError
    monkeypatch.setattr(sat, "load_checklist", mock_load)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "testfw" not in result.output

def test_cli_audit_not_found(monkeypatch):
    runner = CliRunner()
    import sat
    def mock_load(path, name):
        raise FileNotFoundError
    monkeypatch.setattr(sat, "load_checklist", mock_load)

    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_cli_audit_interactive_and_exports(monkeypatch, tmp_path):
    runner = CliRunner()
    import sat

    # Mock checklist data
    mock_data = {
        "framework": "Test FW",
        "items": [
            {"id": "1", "title": "Pass Item"},
            {"id": "2", "title": "Fail Item"},
            {"id": "3", "title": "Skip Item"}
        ]
    }
    monkeypatch.setattr(sat, "load_checklist", lambda x, y: mock_data)

    # Mock exports to use tmp_path
    json_out = tmp_path / "out.json"
    csv_out = tmp_path / "out.csv"
    html_out = tmp_path / "out.html"

    # Test JSON with inputs: Pass, Fail, Notes, Skip
    result = runner.invoke(
        cli,
        ["audit", "-f", "test", "-e", "json", "-o", str(json_out)],
        input="p\nf\nbad note\ns\n"
    )
    assert result.exit_code == 0
    assert "Score  : 33.3%" in result.output
    assert json_out.exists()

    # Test CSV
    result = runner.invoke(
        cli,
        ["audit", "-f", "test", "-e", "csv", "-o", str(csv_out)],
        input="s\ns\ns\n"
    )
    assert result.exit_code == 0
    assert csv_out.exists()

    # Test HTML
    result = runner.invoke(
        cli,
        ["audit", "-f", "test", "-e", "html", "-o", str(html_out)],
        input="p\np\np\n"
    )
    assert result.exit_code == 0
    assert html_out.exists()
