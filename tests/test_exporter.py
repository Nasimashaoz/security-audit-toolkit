import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

sample_results = [
    {"id": "A01", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "note 1"},
    {"id": "A02", "title": "Test 2", "risk": "LOW", "status": "PASS", "notes": ""}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    export_json(sample_results, "TestFW", 50.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "TestFW"
    assert data["score"] == 50.0
    assert len(data["results"]) == 2
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline='') as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 2
        assert reader[0]["id"] == "A01"
        assert reader[0]["title"] == "Test 1"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    export_html(sample_results, "TestFW", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "<title>Audit Report</title>" in content
    assert "<h2>TestFW</h2>" in content
    assert "<strong>50.0%</strong>" in content
    assert "<td>A01</td>" in content
    assert "style='color:red'>FAIL</td>" in content
    assert "style='color:green'>PASS</td>" in content
