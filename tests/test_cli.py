import pytest
from click.testing import CliRunner
from sat import cli, list_frameworks

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_cli_list(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    # Frameworks should be displayed since we have json files in frameworks/
    assert "✓" in result.output

def test_cli_list_empty(runner, monkeypatch, tmp_path):
    import sat
    # Mock FRAMEWORKS_DIR to an empty directory to test empty list
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_cli_audit_interactive(runner, tmp_path, monkeypatch):
    import sat
    # MockFRAMEWORKS_DIR
    mock_frameworks = tmp_path / "frameworks"
    mock_frameworks.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", mock_frameworks)

    # Create mock checklist
    import json
    checklist = {
        "framework": "TEST",
        "items": [
            {"id": "T1", "title": "Test 1", "risk": "HIGH", "description": "d1"},
            {"id": "T2", "title": "Test 2", "risk": "LOW", "description": "d2"},
            {"id": "T3", "title": "Test 3", "risk": "MEDIUM", "description": "d3"}
        ]
    }
    (mock_frameworks / "testfw.json").write_text(json.dumps(checklist))

    # Answers: pass, fail (with notes), skip
    result = runner.invoke(cli, ["audit", "--framework", "testfw"], input="p\nf\nnotes here\ns\n")
    assert result.exit_code == 0
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

def test_cli_audit_export_json(runner, tmp_path, monkeypatch):
    import sat
    mock_frameworks = tmp_path / "frameworks"
    mock_frameworks.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", mock_frameworks)

    import json
    checklist = {
        "framework": "TEST",
        "items": [
            {"id": "T1", "title": "Test 1"}
        ]
    }
    (mock_frameworks / "testfw.json").write_text(json.dumps(checklist))

    out_file = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "json", "--output", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

    content = json.loads(out_file.read_text())
    assert content["score"] == 100.0

def test_cli_audit_export_csv(runner, tmp_path, monkeypatch):
    import sat
    mock_frameworks = tmp_path / "frameworks"
    mock_frameworks.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", mock_frameworks)

    import json
    checklist = {
        "framework": "TEST",
        "items": [
            {"id": "T1", "title": "Test 1"}
        ]
    }
    (mock_frameworks / "testfw.json").write_text(json.dumps(checklist))

    out_file = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "csv", "--output", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

    content = out_file.read_text()
    assert "Test 1" in content

def test_cli_audit_export_html(runner, tmp_path, monkeypatch):
    import sat
    mock_frameworks = tmp_path / "frameworks"
    mock_frameworks.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", mock_frameworks)

    import json
    checklist = {
        "framework": "TEST",
        "items": [
            {"id": "T1", "title": "Test 1"}
        ]
    }
    (mock_frameworks / "testfw.json").write_text(json.dumps(checklist))

    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "--framework", "testfw", "--export", "html", "--output", str(out_file)], input="p\n")
    assert result.exit_code == 0
    assert out_file.exists()

    content = out_file.read_text()
    assert "<html>" in content

def test_cli_audit_framework_not_found(runner, tmp_path, monkeypatch):
    import sat
    mock_frameworks = tmp_path / "frameworks"
    mock_frameworks.mkdir()
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", mock_frameworks)

    result = runner.invoke(cli, ["audit", "--framework", "notfound"])
    assert result.exit_code == 1
    assert "not found" in result.output
