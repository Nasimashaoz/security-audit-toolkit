import json
import csv
from core.exporter import export_json, export_csv, export_html

sample_results = [
    {"id": "1", "title": "Test 1", "risk": "CRITICAL", "status": "PASS", "notes": "good"},
    {"id": "2", "title": "Test 2", "risk": "LOW", "status": "FAIL", "notes": "bad"},
    {"id": "3", "title": "Test 3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    export_json(sample_results, "TEST_FW", 99.9, str(out_file))

    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "TEST_FW"
    assert data["score"] == 99.9
    assert len(data["results"]) == 3
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    export_csv(sample_results, str(out_file))

    with open(out_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "1"
    assert rows[0]["status"] == "PASS"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    export_html(sample_results, "TEST_FW", 50.0, 1, 1, 1, str(out_file))

    html = out_file.read_text()
    assert "TEST_FW" in html
    assert "50.0%" in html
    assert "Test 1" in html
    assert "color:green'>PASS" in html
    assert "color:red'>FAIL" in html
    assert "color:gray'>SKIP" in html
