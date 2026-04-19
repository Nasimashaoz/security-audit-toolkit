import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "Test Framework", 100.0, str(output_file))

    assert output_file.exists()
    data = json.loads(output_file.read_text())
    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": "note"}]
    export_csv(results, str(output_file))

    assert output_file.exists()
    with open(output_file, newline="") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0]["id"] == "1"
        assert reader[0]["title"] == "Test"
        assert reader[0]["risk"] == "HIGH"
        assert reader[0]["status"] == "PASS"
        assert reader[0]["notes"] == "note"

def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_html(results, "Test Framework", 100.0, 1, 0, 0, str(output_file))

    assert output_file.exists()
    content = output_file.read_text()
    assert "Test Framework" in content
    assert "100.0%" in content
    assert "<td>1</td><td>Test</td><td>HIGH</td>" in content
