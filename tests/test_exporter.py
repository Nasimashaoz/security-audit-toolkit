import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "test_output.json"
    results = [
        {"id": "1", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "note 1"}
    ]

    export_json(results, "TEST_FW", 50.0, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        data = json.load(f)

    assert data["framework"] == "TEST_FW"
    assert data["score"] == 50.0
    assert len(data["results"]) == 1
    assert data["results"][0]["id"] == "1"
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "test_output.csv"
    results = [
        {"id": "1", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "note 1"}
    ]

    export_csv(results, str(output_file))

    assert output_file.exists()
    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["id"] == "1"
    assert rows[0]["title"] == "Test 1"

def test_export_html(tmp_path):
    output_file = tmp_path / "test_output.html"
    results = [
        {"id": "1", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "note 1"},
        {"id": "2", "title": "Test 2", "risk": "LOW", "status": "PASS", "notes": "note 2"},
        {"id": "3", "title": "Test 3", "risk": "MEDIUM", "status": "SKIP", "notes": "note 3"}
    ]

    export_html(results, "TEST_FW", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        html = f.read()

    assert "<title>Audit Report</title>" in html
    assert "<h2>TEST_FW</h2>" in html
    assert "<strong>33.3%</strong>" in html
    assert "P:1 F:1 S:1" in html

    # Check rows and coloring logic
    assert "<td style='color:red'>FAIL</td>" in html
    assert "<td style='color:green'>PASS</td>" in html
    assert "<td style='color:gray'>SKIP</td>" in html
