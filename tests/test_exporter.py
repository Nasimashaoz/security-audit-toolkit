import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "A01", "title": "Access Control", "risk": "CRITICAL", "status": "FAIL", "notes": "No checks"},
    {"id": "A02", "title": "Crypto", "risk": "HIGH", "status": "PASS", "notes": ""},
    {"id": "A03", "title": "Injection", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "test.json"
    export_json(results, "Test Framework", 66.7, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test Framework"
    assert data["score"] == 66.7
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "A01"
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "test.csv"
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[0]["status"] == "FAIL"

def test_export_html(tmp_path):
    out_file = tmp_path / "test.html"
    export_html(results, "Test Framework", 66.7, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()

    assert "Test Framework" in html
    assert "66.7%" in html
    assert "P:1 F:1 S:1" in html
    assert "<td>A01</td>" in html
    assert "color:red'>FAIL</td>" in html
    assert "color:green'>PASS</td>" in html
    assert "color:gray'>SKIP</td>" in html
