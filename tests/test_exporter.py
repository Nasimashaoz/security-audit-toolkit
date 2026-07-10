import json
import csv
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "A01", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "Fix it"},
    {"id": "A02", "title": "Test 2", "risk": "MEDIUM", "status": "PASS", "notes": ""},
    {"id": "A03", "title": "Test 3", "risk": "LOW", "status": "SKIP", "notes": "N/A"},
]

def test_export_json(tmp_path):
    output = tmp_path / "test.json"
    export_json(results, "OWASP", 33.3, str(output))

    with open(output) as f:
        data = json.load(f)

    assert data["framework"] == "OWASP"
    assert data["score"] == 33.3
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "A01"
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output = tmp_path / "test.csv"
    export_csv(results, str(output))

    with open(output, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[0]["status"] == "FAIL"
    assert rows[2]["id"] == "A03"
    assert rows[2]["status"] == "SKIP"

def test_export_html(tmp_path):
    output = tmp_path / "test.html"
    export_html(results, "OWASP", 33.3, 1, 1, 1, str(output))

    with open(output) as f:
        html = f.read()

    assert "<title>Audit Report</title>" in html
    assert "<h2>OWASP</h2>" in html
    assert "Score: <strong>33.3%</strong> | P:1 F:1 S:1" in html
    assert "<td>A01</td>" in html
    assert "<td>Test 1</td>" in html
    assert ">FAIL</td>" in html
    assert ">PASS</td>" in html
    assert ">SKIP</td>" in html
