import json
import csv
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "Test FW", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "Test FW"
    assert data["score"] == 100.0
    assert len(data["results"]) == 1
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": "note"}]
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, "r", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "1"
        assert rows[0]["notes"] == "note"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test", "risk": "LOW", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "Test", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "Test FW", 50.0, 1, 1, 1, str(out_file))

    assert out_file.exists()
    html = out_file.read_text()
    assert "Test FW" in html
    assert "Score: <strong>50.0%</strong>" in html
    assert "green'>PASS" in html
    assert "red'>FAIL" in html
    assert "gray'>SKIP" in html
