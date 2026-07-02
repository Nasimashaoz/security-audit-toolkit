import json
import pytest
from click.testing import CliRunner
from sat import cli

@pytest.fixture
def runner():
    return CliRunner()

def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Security Audit Toolkit" in result.output

def test_list_frameworks(runner, monkeypatch, tmp_path):
    import sat
    (tmp_path / "dummy.json").write_text(json.dumps({"framework": "Dummy", "version": "1.0"}))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "dummy" in result.output
    assert "Dummy" in result.output
    assert "v1.0" in result.output

def test_list_frameworks_empty(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "No frameworks found" in result.output

def test_audit_not_found(runner, monkeypatch, tmp_path):
    import sat
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "-f", "missing"])
    assert result.exit_code == 1
    assert "not found" in result.output

def test_audit_interactive(runner, monkeypatch, tmp_path):
    import sat
    data = {
        "framework": "Dummy",
        "items": [
            {"id": "01", "title": "Test1", "risk": "LOW"},
            {"id": "02", "title": "Test2", "risk": "HIGH"},
            {"id": "03", "title": "Test3", "risk": "MEDIUM"}
        ]
    }
    (tmp_path / "dummy.json").write_text(json.dumps(data))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    # Inputs: pass, fail with notes, skip
    inputs = "p\nf\nNotes here\ns\n"

    out_file = tmp_path / "out.json"
    result = runner.invoke(cli, ["audit", "-f", "dummy", "-e", "json", "-o", str(out_file)], input=inputs)

    assert result.exit_code == 0
    assert "Score  : 33.3%" in result.output
    assert "Passed : 1" in result.output
    assert "Failed : 1" in result.output
    assert "Skipped: 1" in result.output

    assert out_file.exists()
    with open(out_file) as f:
        exported = json.load(f)

    assert exported["score"] == 33.3
    assert len(exported["results"]) == 3
    assert exported["results"][0]["status"] == "PASS"
    assert exported["results"][1]["status"] == "FAIL"
    assert exported["results"][1]["notes"] == "Notes here"
    assert exported["results"][2]["status"] == "SKIP"

def test_audit_interactive_no_items(runner, monkeypatch, tmp_path):
    import sat
    data = {"framework": "Empty"}
    (tmp_path / "empty.json").write_text(json.dumps(data))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    result = runner.invoke(cli, ["audit", "-f", "empty"])

    assert result.exit_code == 0
    assert "Score  : 0.0%" in result.output
    assert "Items     : 0" in result.output

def test_audit_export_csv_html(runner, monkeypatch, tmp_path):
    import sat
    data = {
        "framework": "Dummy",
        "items": [
            {"id": "01", "title": "Test1", "risk": "LOW"}
        ]
    }
    (tmp_path / "dummy.json").write_text(json.dumps(data))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)

    out_csv = tmp_path / "out.csv"
    result_csv = runner.invoke(cli, ["audit", "-f", "dummy", "-e", "csv", "-o", str(out_csv)], input="p\n")
    assert result_csv.exit_code == 0
    assert out_csv.exists()

    out_html = tmp_path / "out.html"
    result_html = runner.invoke(cli, ["audit", "-f", "dummy", "-e", "html", "-o", str(out_html)], input="f\nnotes\n")
    assert result_html.exit_code == 0
    assert out_html.exists()

def test_audit_no_output_file(runner, monkeypatch, tmp_path):
    import sat
    data = {
        "framework": "Dummy",
        "items": []
    }
    (tmp_path / "dummy.json").write_text(json.dumps(data))
    monkeypatch.setattr(sat, "FRAMEWORKS_DIR", tmp_path)
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(cli, ["audit", "-f", "dummy", "-e", "json"])
    assert result.exit_code == 0

    files = list(tmp_path.glob("audit_dummy_*.json"))
    assert len(files) == 1
