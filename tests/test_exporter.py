import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    results = [{"id": "1", "status": "PASS"}]
    export_json(results, "Test Framework", 100.0, str(output_file))

    data = json.loads(output_file.read_text())
    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_csv(results, str(output_file))

    with open(output_file, newline='') as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0]["id"] == "1"
        assert reader[0]["status"] == "PASS"

def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    results = [
        {"id": "1", "title": "Test1", "risk": "LOW", "status": "PASS", "notes": "n1"},
        {"id": "2", "title": "Test2", "risk": "HIGH", "status": "FAIL", "notes": "n2"},
        {"id": "3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": "n3"}
    ]
    export_html(results, "Test Framework", 33.3, 1, 1, 1, str(output_file))

    content = output_file.read_text()
    assert "<title>Audit Report</title>" in content
    assert "Test Framework" in content
    assert "33.3%" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content
