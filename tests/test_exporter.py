import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "A1", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
    {"id": "A2", "title": "Test 2", "risk": "MEDIUM", "status": "FAIL", "notes": "Oops"},
    {"id": "A3", "title": "Test 3", "risk": "LOW", "status": "SKIP", "notes": ""}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    export_json(results, "Test Framework", 80.0, str(out_file))

    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test Framework"
    assert data["score"] == 80.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    export_csv(results, str(out_file))

    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A1"
    assert rows[1]["status"] == "FAIL"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    export_html(results, "Test Framework", 80.0, 1, 1, 1, str(out_file))

    with open(out_file) as f:
        content = f.read()

    assert "Test Framework" in content
    assert "80.0%" in content
    assert "A1" in content
    assert "A2" in content
    assert "A3" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content
