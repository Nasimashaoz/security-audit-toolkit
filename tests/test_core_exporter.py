import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

sample_results = [
    {"id": "A01", "title": "Test Control", "risk": "HIGH", "status": "FAIL", "notes": "Fails here"}
]

def test_export_json(tmp_path):
    output_file = tmp_path / "test_out.json"
    export_json(sample_results, "TestFramework", 75.0, str(output_file))

    with open(output_file, "r") as f:
        data = json.load(f)

    assert data["framework"] == "TestFramework"
    assert data["score"] == 75.0
    assert len(data["results"]) == 1
    assert data["results"][0]["id"] == "A01"
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "test_out.csv"
    export_csv(sample_results, str(output_file))

    with open(output_file, "r") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["id"] == "A01"
    assert rows[0]["notes"] == "Fails here"

def test_export_html(tmp_path):
    output_file = tmp_path / "test_out.html"
    export_html(sample_results, "TestFramework", 75.0, 5, 2, 1, str(output_file))

    with open(output_file, "r") as f:
        content = f.read()

    assert "<title>Audit Report</title>" in content
    assert "<h2>TestFramework</h2>" in content
    assert "<strong>75.0%</strong>" in content
    assert "P:5 F:2 S:1" in content
    assert "<td>A01</td>" in content
    assert "style='color:red'" in content # because it is FAIL
