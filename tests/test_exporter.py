import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    results = [{"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"
    export_json(results, "FW", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "FW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": "n1"}]
    out_file = tmp_path / "out.csv"
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0] == results[0]

def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "LOW", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "out.html"
    export_html(results, "FW", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "FW" in content
    assert "33.3%" in content
    assert "green'>PASS" in content
    assert "red'>FAIL" in content
    assert "gray'>SKIP" in content
