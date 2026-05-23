import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"

    export_json(results, "TEST_FW", 100.0, str(out_file))

    data = json.loads(out_file.read_text())
    assert data["framework"] == "TEST_FW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": "ok"}]
    out_file = tmp_path / "out.csv"

    export_csv(results, str(out_file))

    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["id"] == "1"
    assert rows[0]["notes"] == "ok"

def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "Test1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": "later"}
    ]
    out_file = tmp_path / "out.html"

    export_html(results, "TEST_FW", 33.3, 1, 1, 1, str(out_file))

    content = out_file.read_text()
    assert "TEST_FW" in content
    assert "33.3%" in content
    assert "Test1" in content
    assert "Test2" in content
    assert "Test3" in content
    # Assert colors based on status (green, red, gray)
    assert "color:green" in content
    assert "color:red" in content
    assert "color:gray" in content
