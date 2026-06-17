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
    export_json(sample_results, "TestFW", 50.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "TestFW"
    assert data["score"] == 50.0
    assert len(data["results"]) == 2

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = list(csv.DictReader(f))
    assert len(reader) == 2
    assert reader[0]["id"] == "A1"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    export_html(sample_results, "TestFW", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    html_content = out_file.read_text()
    assert "TestFW" in html_content
    assert "50.0%" in html_content
    assert "Test 1" in html_content
    assert "Oops" in html_content
