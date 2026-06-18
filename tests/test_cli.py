import json
from pathlib import Path
from click.testing import CliRunner
from sat import cli

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output
    assert "Run structured security audit checklists" in result.output

def test_cli_list_frameworks(monkeypatch, tmp_path):
    # Mock framework directory
    (tmp_path / "mockfw.json").touch()
    with open(tmp_path / "mockfw.json", "w") as f:
        json.dump({"framework": "Mock FW", "version": "1.0"}, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "mockfw" in result.output

def test_cli_list_frameworks_empty(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_not_found(monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "nonexistent"])
    assert result.exit_code == 1
    assert "Framework 'nonexistent' not found" in result.output

def test_cli_audit_interactive_no_export(monkeypatch, tmp_path):
    mock_data = {
        "framework": "Test FW",
        "items": [
            {"id": "01", "title": "First", "risk": "LOW"},
            {"id": "02", "title": "Second", "risk": "HIGH"},
            {"id": "03", "title": "Third", "risk": "MEDIUM"}
        ]
    }
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    # input: p (pass), f + note (fail), s (skip)
    result = runner.invoke(cli, ["audit", "--framework", "testfw"], input="p\nf\nMy Note\ns\n")
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_cli_audit_export_json(monkeypatch, tmp_path):
    mock_data = {
        "framework": "Test FW",
        "items": [
            {"id": "01", "title": "First"}
        ]
    }
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.json"

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "json", "--output", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

    with open(out_file) as f:
        data = json.load(f)
    assert data["score"] == 100.0

def test_cli_audit_export_csv(monkeypatch, tmp_path):
    mock_data = {"framework": "Test FW", "items": [{"id": "01", "title": "First"}]}
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.csv"

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "csv", "--output", str(out_file)], input="s\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_export_html(monkeypatch, tmp_path):
    mock_data = {"framework": "Test FW", "items": [{"id": "01", "title": "First"}]}
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    out_file = tmp_path / "out.html"

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "html", "--output", str(out_file)], input="f\nNote\n")
    assert result.exit_code == 0
    assert out_file.exists()

def test_cli_audit_empty_items(monkeypatch, tmp_path):
    mock_data = {"framework": "Empty FW", "items": []}
    with open(tmp_path / "empty.json", "w") as f:
        json.dump(mock_data, f)

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "--framework", "empty"])
    assert result.exit_code == 0
    assert "Score  : 0%" in result.output
