import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "TEST_FW", 100.0, str(output_file))

    assert output_file.exists()
    data = json.loads(output_file.read_text())
    assert data["framework"] == "TEST_FW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": "ok"}]
    export_csv(results, str(output_file))

    assert output_file.exists()
    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "1"
        assert rows[0]["title"] == "Test"
        assert rows[0]["status"] == "PASS"

def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    results = [
        {"id": "1", "title": "Test1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test2", "risk": "LOW", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "TEST_FW", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()
    content = output_file.read_text()
    assert "Audit Report" in content
    assert "TEST_FW" in content
    assert "33.3%" in content
    assert "Test1" in content
    assert "Test2" in content
    assert "Test3" in content
    assert "color:green" in content
    assert "color:red" in content
    assert "color:gray" in content
