import pytest
import json
from click.testing import CliRunner
from sat import cli, load_framework, list_frameworks

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(monkeypatch, tmp_path):
    # Setup mock frameworks
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    (frameworks_dir / "test1.json").write_text('{"framework": "Test1", "version": "1.0"}')
    (frameworks_dir / "test2.json").write_text('{"framework": "Test2"}')

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "test1" in result.output
    assert "Test1 (v1.0)" in result.output
    assert "test2" in result.output
    assert "Test2 (vN/A)" in result.output

def test_list_frameworks_empty(monkeypatch, tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_success(monkeypatch, tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    test_json = {
        "framework": "Test",
        "items": [
            {"id": "A01", "title": "First", "risk": "CRITICAL"},
            {"id": "A02", "title": "Second"},
            {"id": "A03", "title": "Third"}
        ]
    }
    (frameworks_dir / "testfw.json").write_text(json.dumps(test_json))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)

    runner = CliRunner()
    # P for pass, F for fail (then note), S for skip
    # A01: p (pass)
    # A02: f (fail) -> note (test note)
    # A03: s (skip)
    inputs = "p\nf\ntest note\ns\n"

    result = runner.invoke(cli, ["audit", "-f", "testfw"], input=inputs)
    assert result.exit_code == 0
    assert "Framework : Test" in result.output
    assert "Items     : 3" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output
    assert "Score  : 33.3%" in result.output

def test_audit_empty_items(monkeypatch, tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    test_json = {
        "framework": "TestEmpty"
    }
    (frameworks_dir / "emptyfw.json").write_text(json.dumps(test_json))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "emptyfw"])
    assert result.exit_code == 0
    assert "Items     : 0" in result.output
    assert "Score  : 0%" in result.output

def test_audit_missing_framework(monkeypatch, tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "Framework 'missing' not found" in result.output

def test_audit_export_json(monkeypatch, tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    test_json = {
        "framework": "Test",
        "items": [{"id": "A01", "title": "First", "risk": "CRITICAL"}]
    }
    (frameworks_dir / "testfw.json").write_text(json.dumps(test_json))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)

    runner = CliRunner()
    out_file = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "json", "-o", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()
    assert "Report exported" in result.output

def test_audit_export_csv(monkeypatch, tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    test_json = {
        "framework": "Test",
        "items": [{"id": "A01", "title": "First", "risk": "CRITICAL"}]
    }
    (frameworks_dir / "testfw.json").write_text(json.dumps(test_json))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)

    runner = CliRunner()
    out_file = tmp_path / "out.csv"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "csv", "-o", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()

def test_audit_export_html(monkeypatch, tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    test_json = {
        "framework": "Test",
        "items": [{"id": "A01", "title": "First", "risk": "CRITICAL"}]
    }
    (frameworks_dir / "testfw.json").write_text(json.dumps(test_json))

    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", frameworks_dir)

    runner = CliRunner()
    out_file = tmp_path / "out.html"
    result = runner.invoke(cli, ["audit", "-f", "testfw", "-e", "html", "-o", str(out_file)], input="p\n")

    assert result.exit_code == 0
    assert out_file.exists()
