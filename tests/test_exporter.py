import json
import csv
from core import exporter

RESULTS = [
    {"id": "A01", "title": "Test 1", "risk": "CRITICAL", "status": "PASS", "notes": "OK"},
    {"id": "A02", "title": "Test 2", "risk": "LOW", "status": "FAIL", "notes": "Bad"}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "output.json"
    exporter.export_json(RESULTS, "Test Framework", 50.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test Framework"
    assert data["score"] == 50.0
    assert data["results"] == RESULTS
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "output.csv"
    exporter.export_csv(RESULTS, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = list(csv.DictReader(f))

    assert len(reader) == 2
    assert reader[0]["id"] == "A01"
    assert reader[0]["status"] == "PASS"
    assert reader[1]["id"] == "A02"
    assert reader[1]["status"] == "FAIL"

def test_export_html(tmp_path):
    out_file = tmp_path / "output.html"
    exporter.export_html(RESULTS, "Test Framework", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()

    assert "Test Framework" in content
    assert "50.0%" in content
    assert "A01" in content
    assert "A02" in content
    assert "P:1" in content
    assert "F:1" in content
    assert "S:0" in content
