import json
import csv
from pathlib import Path
from core import exporter

RESULTS = [
    {"id": "01", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
    {"id": "02", "title": "Test 2", "risk": "MEDIUM", "status": "FAIL", "notes": "Oops"},
    {"id": "03", "title": "Test 3", "risk": "LOW", "status": "SKIP", "notes": "N/A"},
]

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    exporter.export_json(RESULTS, "TestFW", 66.7, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "TestFW"
    assert data["score"] == 66.7
    assert data["results"] == RESULTS
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    exporter.export_csv(RESULTS, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = list(csv.DictReader(f))

    assert len(reader) == 3
    assert reader[0]["id"] == "01"
    assert reader[1]["status"] == "FAIL"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    exporter.export_html(RESULTS, "TestFW", 66.7, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()

    assert "TestFW" in content
    assert "66.7%" in content
    assert "Test 1" in content
    assert "Test 2" in content
    assert "Test 3" in content
    assert "Oops" in content
