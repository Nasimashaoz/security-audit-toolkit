import json
import pytest
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_base(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # Test empty frameworks
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

    # Test with framework
    data = {"framework": "Test FW", "version": "1.0"}
    path = tmp_path / "test.json"
    path.write_text(json.dumps(data))

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Test FW" in result.output
    assert "v1.0" in result.output

    # Test with unreadable framework (simulate FileNotFoundError)
    (tmp_path / "broken.json").touch()
    def mock_load(*args):
        raise FileNotFoundError()
    monkeypatch.setattr(sat, "load_checklist", mock_load)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0 # error is suppressed in loop

def test_cli_audit_not_found(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "-f", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_cli_audit(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    data = {
        "framework": "Test FW",
        "items": [
            {"id": "A1", "title": "T1", "risk": "CRITICAL"},
            {"id": "A2", "title": "T2", "risk": "LOW"},
            {"id": "A3", "title": "T3", "risk": "MEDIUM"}
        ]
    }
    path = tmp_path / "test.json"
    path.write_text(json.dumps(data))

    # Input: skip, pass, fail with notes
    user_input = "s\np\nf\nnotes here\n"

    # Test JSON export
    out_json = tmp_path / "out.json"
    result = runner.invoke(
        cli,
        ["audit", "-f", "test", "-e", "json", "-o", str(out_json)],
        input=user_input
    )
    assert result.exit_code == 0
    assert out_json.exists()

    # Test CSV export
    out_csv = tmp_path / "out.csv"
    result = runner.invoke(
        cli,
        ["audit", "-f", "test", "-e", "csv", "-o", str(out_csv)],
        input=user_input
    )
    assert result.exit_code == 0
    assert out_csv.exists()

    # Test HTML export
    out_html = tmp_path / "out.html"
    result = runner.invoke(
        cli,
        ["audit", "-f", "test", "-e", "html", "-o", str(out_html)],
        input=user_input
    )
    assert result.exit_code == 0
    assert out_html.exists()

def test_cli_audit_no_items_and_no_export(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    data = {"framework": "Test FW"}
    path = tmp_path / "test.json"
    path.write_text(json.dumps(data))

    result = runner.invoke(cli, ["audit", "-f", "test"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
