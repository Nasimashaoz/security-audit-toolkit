import json
import csv
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"

    export_json(results, "MockFW", 100.0, str(out_file))

    data = json.loads(out_file.read_text())
    assert data["framework"] == "MockFW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": "notes"}]
    out_file = tmp_path / "out.csv"

    export_csv(results, str(out_file))

    with open(out_file, "r") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0] == results[0]

def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "Test Pass", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test Fail", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "Test Skip", "risk": "MEDIUM", "status": "SKIP", "notes": ""},
    ]
    out_file = tmp_path / "out.html"

    export_html(results, "MockFW", 33.3, 1, 1, 1, str(out_file))

    html = out_file.read_text()
    assert "MockFW" in html
    assert "33.3%" in html
    assert "Test Pass" in html
    assert "Test Fail" in html
    assert "Test Skip" in html
    assert "color:green" in html
    assert "color:red" in html
    assert "color:gray" in html
