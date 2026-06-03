import json
import csv
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "A01", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "Test Framework", 100.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "Test Framework"
        assert data["score"] == 100.0
        assert data["results"] == results
        assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "A01", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": "good"}]
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0] == results[0]

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "A01", "title": "Test1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Test2", "risk": "LOW", "status": "FAIL", "notes": "bad"},
        {"id": "A03", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "HTML Framework", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "HTML Framework" in content
    assert "33.3%" in content
    assert "A01" in content
    assert "A02" in content
    assert "A03" in content
    assert "PASS" in content
    assert "FAIL" in content
    assert "SKIP" in content
