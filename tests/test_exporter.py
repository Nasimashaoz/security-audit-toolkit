import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "test.json"

    export_json(results, "TEST_FW", 100.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "TEST_FW"
    assert data["score"] == 100.0
    assert len(data["results"]) == 1

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "test.csv"

    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["id"] == "1"

def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "Pass Test", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Fail Test", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "Skip Test", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "test.html"

    export_html(results, "TEST_FW", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "TEST_FW" in content
    assert "33.3%" in content
    assert "green'>PASS" in content
    assert "red'>FAIL" in content
    assert "gray'>SKIP" in content
