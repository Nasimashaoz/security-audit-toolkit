import json
import csv
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "test.json"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_json(results, "TEST_FW", 100.0, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        data = json.load(f)
        assert data["framework"] == "TEST_FW"
        assert data["score"] == 100.0
        assert data["results"] == results
        assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "test.csv"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": "ok"}]
    export_csv(results, str(output_file))

    assert output_file.exists()
    with open(output_file, newline="") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0] == results[0]

def test_export_html(tmp_path):
    output_file = tmp_path / "test.html"
    results = [
        {"id": "1", "title": "Test1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "TEST_FW", 50.0, 1, 1, 1, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        html = f.read()
        assert "TEST_FW" in html
        assert "Score: <strong>50.0%</strong>" in html
        assert "Test1" in html
        assert "Test2" in html
        assert "Test3" in html
        assert "color:green" in html
        assert "color:red" in html
        assert "color:gray" in html
