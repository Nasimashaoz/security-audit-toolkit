import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output = tmp_path / "out.json"
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_json(results, "TEST", 100.0, str(output))

    assert output.exists()
    with open(output) as f:
        data = json.load(f)
    assert data["framework"] == "TEST"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_csv(results, str(output))

    assert output.exists()
    with open(output) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["id"] == "1"

def test_export_html(tmp_path):
    output = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "TEST_FW", 33.3, 1, 1, 1, str(output))

    assert output.exists()
    content = output.read_text()
    assert "TEST_FW" in content
    assert "33.3%" in content
    assert "T1" in content
    assert "T2" in content
    assert "T3" in content
