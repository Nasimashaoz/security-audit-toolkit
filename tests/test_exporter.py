import json
import csv
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "A1", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "Fix it"},
    {"id": "A2", "title": "Test 2", "risk": "LOW", "status": "PASS", "notes": ""},
    {"id": "A3", "title": "Test 3", "risk": "MEDIUM", "status": "SKIP", "notes": "N/A"}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    export_json(results, "MyFramework", 33.3, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "MyFramework"
    assert data["score"] == 33.3
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "A1"
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A1"
    assert rows[0]["title"] == "Test 1"
    assert rows[0]["risk"] == "HIGH"
    assert rows[0]["status"] == "FAIL"
    assert rows[0]["notes"] == "Fix it"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    export_html(results, "MyFramework", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()

    assert "Audit Report" in html
    assert "MyFramework" in html
    assert "33.3%" in html
    assert "P:1 F:1 S:1" in html
    assert "<td>A1</td>" in html
    assert "<td style='color:red'>FAIL</td>" in html
    assert "<td style='color:green'>PASS</td>" in html
    assert "<td style='color:gray'>SKIP</td>" in html
