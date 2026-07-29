import json
import csv
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary, console

def test_get_available_frameworks(tmp_path):
    (tmp_path / "a.json").touch()
    (tmp_path / "c.json").touch()
    (tmp_path / "b.json").touch()
    (tmp_path / "ignored.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert frameworks == ["a", "b", "c"]

def test_load_checklist_success(tmp_path):
    file_path = tmp_path / "testfw.json"
    data = {"framework": "test"}
    file_path.write_text(json.dumps(data))

    result = load_checklist(tmp_path, "testfw")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing")

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "1", "title": "test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "fw", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "fw"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "1", "title": "test", "risk": "HIGH", "status": "PASS", "notes": "n"}]
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0] == {"id": "1", "title": "test", "risk": "HIGH", "status": "PASS", "notes": "n"}

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "test1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "test2", "risk": "LOW", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""},
    ]
    export_html(results, "fw", 50.0, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "<h2>fw</h2>" in content
    assert "Score: <strong>50.0%</strong>" in content
    assert "P:1 F:1 S:1" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content

def test_print_header():
    with console.capture() as capture:
        print_header("1.0")
    assert "Security Audit Toolkit v1.0" in capture.get()

def test_print_item():
    item_medium = {"id": "1", "title": "t", "risk": "MEDIUM", "description": "d"}
    with console.capture() as capture:
        print_item(1, item_medium)
    out = capture.get()
    assert "[1] 1 - t" in out
    assert "Risk: MEDIUM" in out
    assert "d" in out

    item_missing_risk = {"id": "1", "title": "t"}
    with console.capture() as capture:
        print_item(2, item_missing_risk)
    out = capture.get()
    assert "Risk: MEDIUM" in out

    item_unknown = {"id": "1", "title": "t", "risk": "UNKNOWN"}
    with console.capture() as capture:
        print_item(2, item_unknown)
    out = capture.get()
    assert "Risk: UNKNOWN" in out

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 5, 2, 75.5)
    out = capture.get()
    assert "Passed : 10" in out
    assert "Failed : 5" in out
    assert "Skipped: 2" in out
    assert "Score  : 75.5%" in out
