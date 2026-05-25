import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

sample_results = [
    {"id": "A1", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
    {"id": "A2", "title": "Test 2", "risk": "LOW", "status": "FAIL", "notes": "Oops"}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    export_json(sample_results, "Test FW", 50.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test FW"
    assert data["score"] == 50.0
    assert len(data["results"]) == 2
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 2
    assert rows[0]["id"] == "A1"
    assert rows[1]["notes"] == "Oops"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    export_html(sample_results, "Test FW", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()

    assert "Security Audit Report" in content
    assert "Test FW" in content
    assert "Score: <strong>50.0%</strong>" in content
    assert "<td>A1</td>" in content
    assert "<td>Oops</td>" in content
