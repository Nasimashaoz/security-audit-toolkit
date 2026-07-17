import json
import csv
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    results = [{"id": "A1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "TEST", 100.0, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        data = json.load(f)
    assert data["framework"] == "TEST"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    results = [{"id": "A1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": "good"}]
    export_csv(results, str(output_file))

    assert output_file.exists()
    with open(output_file, newline="") as f:
        reader = list(csv.DictReader(f))
    assert len(reader) == 1
    assert reader[0]["id"] == "A1"
    assert reader[0]["notes"] == "good"

def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    results = [
        {"id": "A1", "title": "Test1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A2", "title": "Test2", "risk": "LOW", "status": "FAIL", "notes": "bad"},
        {"id": "A3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "TEST", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        content = f.read()
    assert "<title>Audit Report</title>" in content
    assert "TEST" in content
    assert "Score: <strong>33.3%</strong>" in content
    assert "<td>A1</td>" in content
    assert "style='color:green'>PASS</td>" in content
    assert "style='color:red'>FAIL</td>" in content
    assert "style='color:gray'>SKIP</td>" in content
