import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

sample_results = [
    {"id": "A01", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "Need fix"},
    {"id": "A02", "title": "Test 2", "risk": "LOW", "status": "PASS", "notes": ""},
    {"id": "A03", "title": "Test 3", "risk": "MEDIUM", "status": "SKIP", "notes": "Skipped it"},
]

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    export_json(sample_results, "TEST_FW", 50.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "TEST_FW"
    assert data["score"] == 50.0
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[0]["status"] == "FAIL"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    export_html(sample_results, "TEST_FW", 50.0, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()

    assert "<title>Audit Report</title>" in content
    assert "TEST_FW" in content
    assert "Score: <strong>50.0%</strong>" in content
    assert "A01" in content
    assert "color:red" in content
    assert "color:green" in content
    assert "color:gray" in content
