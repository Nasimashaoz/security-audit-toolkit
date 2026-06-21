import json
import csv
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "report.json"
    results = [
        {"id": "A01", "title": "Test Title", "risk": "HIGH", "status": "PASS", "notes": ""}
    ]
    export_json(results, "OWASP", 100.0, str(output_file))

    with open(output_file) as f:
        data = json.load(f)

    assert data["framework"] == "OWASP"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "report.csv"
    results = [
        {"id": "A01", "title": "Test Title", "risk": "HIGH", "status": "PASS", "notes": ""}
    ]
    export_csv(results, str(output_file))

    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0] == results[0]

def test_export_html(tmp_path):
    output_file = tmp_path / "report.html"
    results = [
        {"id": "A01", "title": "Test Title", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Test Title 2", "risk": "LOW", "status": "FAIL", "notes": "Oops"},
        {"id": "A03", "title": "Test Title 3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "OWASP", 33.3, 1, 1, 1, str(output_file))

    with open(output_file) as f:
        content = f.read()

    assert "<title>Audit Report</title>" in content
    assert "<h2>OWASP</h2>" in content
    assert "Score: <strong>33.3%</strong>" in content
    assert "<tr><td>A01</td><td>Test Title</td><td>HIGH</td><td style='color:green'>PASS</td><td></td></tr>" in content
    assert "<tr><td>A02</td><td>Test Title 2</td><td>LOW</td><td style='color:red'>FAIL</td><td>Oops</td></tr>" in content
    assert "<tr><td>A03</td><td>Test Title 3</td><td>MEDIUM</td><td style='color:gray'>SKIP</td><td></td></tr>" in content
