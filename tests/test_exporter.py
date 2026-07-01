import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    results = [{"id": "1", "title": "A", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "test.json"
    export_json(results, "MOCK", 100.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "MOCK"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "A", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "test.csv"
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["id"] == "1"

def test_export_html(tmp_path):
    results = [{"id": "1", "title": "A", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "test.html"
    export_html(results, "MOCK", 100.0, 1, 0, 0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()

    assert "MOCK" in html
    assert "100.0%" in html
    assert "<td>PASS</td>" in html or ">PASS</td>" in html
