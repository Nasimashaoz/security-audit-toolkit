import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "1", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
    {"id": "2", "title": "Test 2", "risk": "MEDIUM", "status": "FAIL", "notes": "Oops"}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "test.json"
    export_json(results, "Test FW", 50.0, str(out_file))

    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test FW"
    assert data["score"] == 50.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "test.csv"
    export_csv(results, str(out_file))

    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 2
    assert rows[0]["id"] == "1"
    assert rows[0]["status"] == "PASS"
    assert rows[1]["notes"] == "Oops"

def test_export_html(tmp_path):
    out_file = tmp_path / "test.html"
    export_html(results, "Test FW", 50.0, 1, 1, 0, str(out_file))

    with open(out_file) as f:
        html = f.read()

    assert "<title>Audit Report</title>" in html
    assert "Test FW" in html
    assert "50.0%" in html
    assert "P:1 F:1 S:0" in html
    assert "Test 1" in html
    assert "Test 2" in html
    assert "Oops" in html
