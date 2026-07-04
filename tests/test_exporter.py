import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "1", "status": "PASS"}]
    export_json(results, "TestFW", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "TestFW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline='') as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0]["id"] == "1"
        assert reader[0]["status"] == "PASS"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "LOW", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "TestFW", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "TestFW" in content
    assert "33.3%" in content
    assert "color:green" in content
    assert "color:red" in content
    assert "color:gray" in content
