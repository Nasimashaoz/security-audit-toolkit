import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    results = [{"id": "A01", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]

    export_json(results, "Test Framework", 100.0, str(output_file))

    assert output_file.exists()

    with open(output_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    results = [{"id": "A01", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]

    export_csv(results, str(output_file))

    assert output_file.exists()

    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0] == results[0]

def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    results = [
        {"id": "A01", "title": "Test1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Test2", "risk": "MEDIUM", "status": "FAIL", "notes": "Failed it"},
        {"id": "A03", "title": "Test3", "risk": "LOW", "status": "SKIP", "notes": ""}
    ]

    export_html(results, "Test Framework", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()

    with open(output_file) as f:
        html = f.read()

    assert "Test Framework" in html
    assert "33.3%" in html
    assert "P:1 F:1 S:1" in html
    assert "Test1" in html
    assert "Test2" in html
    assert "Test3" in html
    assert "color:green" in html
    assert "color:red" in html
    assert "color:gray" in html
