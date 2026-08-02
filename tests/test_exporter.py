import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

results = [{"id": "1", "title": "A", "risk": "HIGH", "status": "PASS", "notes": ""}]

def test_export_json(tmp_path):
    output = tmp_path / "test.json"
    export_json(results, "Test", 100.0, str(output))
    assert output.exists()
    with open(output) as f:
        data = json.load(f)
    assert data["framework"] == "Test"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output = tmp_path / "test.csv"
    export_csv(results, str(output))
    assert output.exists()
    with open(output, newline="") as f:
        reader = list(csv.DictReader(f))
    assert reader == results

def test_export_html(tmp_path):
    output = tmp_path / "test.html"
    export_html(results, "Test", 100.0, 1, 0, 0, str(output))
    assert output.exists()
    with open(output) as f:
        content = f.read()
    assert "Security Audit Report" in content
    assert "Test" in content
    assert "100.0%" in content
    assert "<td>1</td><td>A</td><td>HIGH</td>" in content

    # Test FAIL path for green/red coloring logic
    results_fail = [{"id": "2", "title": "B", "risk": "LOW", "status": "FAIL", "notes": "fail"}]
    export_html(results_fail, "Test", 0.0, 0, 1, 0, str(output))
    with open(output) as f:
        content = f.read()
    assert "<td style='color:red'>FAIL</td>" in content

    # Test SKIP path for gray coloring logic
    results_skip = [{"id": "3", "title": "C", "risk": "LOW", "status": "SKIP", "notes": "skip"}]
    export_html(results_skip, "Test", 0.0, 0, 0, 1, str(output))
    with open(output) as f:
        content = f.read()
    assert "<td style='color:gray'>SKIP</td>" in content
