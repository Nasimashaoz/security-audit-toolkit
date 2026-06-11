import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "test_report.json"
    results = [{"id": "A01", "title": "Test", "risk": "CRITICAL", "status": "PASS", "notes": ""}]

    export_json(results, "OWASP", 100.0, str(output_file))

    assert output_file.exists()
    data = json.loads(output_file.read_text())
    assert data["framework"] == "OWASP"
    assert data["score"] == 100.0
    assert len(data["results"]) == 1
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "test_report.csv"
    results = [{"id": "A01", "title": "Test", "risk": "CRITICAL", "status": "FAIL", "notes": "Fix this"}]

    export_csv(results, str(output_file))

    assert output_file.exists()
    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "A01"
        assert rows[0]["status"] == "FAIL"
        assert rows[0]["notes"] == "Fix this"

def test_export_html(tmp_path):
    output_file = tmp_path / "test_report.html"
    results = [
        {"id": "A01", "title": "Test1", "risk": "CRITICAL", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Test2", "risk": "HIGH", "status": "FAIL", "notes": "Issue"},
        {"id": "A03", "title": "Test3", "risk": "LOW", "status": "SKIP", "notes": ""}
    ]

    export_html(results, "OWASP", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()
    html_content = output_file.read_text()
    assert "<h2>OWASP</h2>" in html_content
    assert "Score: <strong>33.3%</strong> | P:1 F:1 S:1" in html_content
    assert "<td>A01</td>" in html_content
    assert "<td style='color:green'>PASS</td>" in html_content
    assert "<td style='color:red'>FAIL</td>" in html_content
    assert "<td style='color:gray'>SKIP</td>" in html_content
