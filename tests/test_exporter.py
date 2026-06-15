import json
import csv
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "output.json"

    export_json(results, "Test Framework", 100.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "output.csv"

    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0] == results[0]

def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "Test 1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test 2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "Test 3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "output.html"

    export_html(results, "Test Framework", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()

    assert "Audit Report" in content
    assert "Test Framework" in content
    assert "33.3%" in content
    assert "P:1 F:1 S:1" in content
    assert "Test 1" in content
    assert "Test 2" in content
    assert "Test 3" in content
    assert "color:green" in content
    assert "color:red" in content
    assert "color:gray" in content
