import json
import csv
from pathlib import Path
from core import exporter

def test_export_json(tmp_path):
    results = [{"id": "T1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"

    exporter.export_json(results, "TEST", 100.0, str(out_file))

    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "TEST"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "T1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": "note"}]
    out_file = tmp_path / "out.csv"

    exporter.export_csv(results, str(out_file))

    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["id"] == "T1"
    assert rows[0]["title"] == "Test"
    assert rows[0]["risk"] == "LOW"
    assert rows[0]["status"] == "PASS"
    assert rows[0]["notes"] == "note"

def test_export_html(tmp_path):
    results = [
        {"id": "T1", "title": "Test Pass", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "T2", "title": "Test Fail", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "T3", "title": "Test Skip", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "out.html"

    exporter.export_html(results, "TEST", 33.3, 1, 1, 1, str(out_file))

    with open(out_file) as f:
        html = f.read()

    assert "Audit Report" in html
    assert "TEST" in html
    assert "33.3%" in html
    assert "T1" in html
    assert "T2" in html
    assert "T3" in html
    assert "color:green'>PASS" in html
    assert "color:red'>FAIL" in html
    assert "color:gray'>SKIP" in html
