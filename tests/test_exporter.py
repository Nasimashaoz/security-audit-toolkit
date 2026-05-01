import json
import csv
from pathlib import Path
from core import exporter

dummy_results = [
    {"id": "A01", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
    {"id": "A02", "title": "Test 2", "risk": "MEDIUM", "status": "FAIL", "notes": "Oops"},
]

def test_export_json(tmp_path):
    out = tmp_path / "out.json"
    exporter.export_json(dummy_results, "Test FW", 50.0, str(out))
    assert out.exists()

    with open(out) as f:
        data = json.load(f)
    assert data["framework"] == "Test FW"
    assert data["score"] == 50.0
    assert len(data["results"]) == 2

def test_export_csv(tmp_path):
    out = tmp_path / "out.csv"
    exporter.export_csv(dummy_results, str(out))
    assert out.exists()

    with open(out, newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 2
    assert rows[0]["id"] == "A01"
    assert rows[1]["status"] == "FAIL"

def test_export_html(tmp_path):
    out = tmp_path / "out.html"
    exporter.export_html(dummy_results, "Test FW", 50.0, 1, 1, 0, str(out))
    assert out.exists()

    with open(out) as f:
        content = f.read()
    assert "Test FW" in content
    assert "50.0%" in content
    assert "Test 1" in content
    assert "Test 2" in content
    assert "Oops" in content
