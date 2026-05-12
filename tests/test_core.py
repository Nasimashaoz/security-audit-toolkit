import pytest
import json
import csv
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary
from rich.console import Console

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "fw3.txt").touch() # Should ignore non-json
    fws = get_available_frameworks(tmp_path)
    assert set(fws) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "testfw.json"
    data = {"framework": "TESTFW", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(tmp_path, "testfw")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missingfw")

def test_export_json(tmp_path):
    out = tmp_path / "out.json"
    export_json([{"id": "1"}], "TESTFW", 100.0, str(out))
    assert out.exists()
    with open(out) as f:
        data = json.load(f)
    assert data["framework"] == "TESTFW"
    assert data["score"] == 100.0
    assert len(data["results"]) == 1

def test_export_csv(tmp_path):
    out = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_csv(results, str(out))
    assert out.exists()
    with open(out, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["id"] == "1"

def test_export_html(tmp_path):
    out = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "TESTFW", 33.3, 1, 1, 1, str(out))
    assert out.exists()
    with open(out) as f:
        content = f.read()
    assert "TESTFW" in content
    assert "33.3%" in content
    assert "green" in content
    assert "red" in content
    assert "gray" in content

def test_print_header(capsys):
    print_header("1.0")
    # rich output to stdout
    pass # we can test via CLI runner instead or mock console, let's keep it simple

def test_print_item(capsys):
    print_item(1, {"id": "ID", "title": "TITLE", "risk": "CRITICAL", "description": "DESC"})
    print_item(2, {"id": "ID2", "title": "TITLE2"}) # default risk
    pass

def test_print_summary(capsys):
    print_summary(1, 2, 3, 50.0)
    pass
