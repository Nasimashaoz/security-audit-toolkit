import json
import csv
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    output_file = tmp_path / "report.json"
    results = [{"id": "A01", "status": "PASS"}]

    export_json(results, "OWASP", 100.0, str(output_file))

    assert output_file.exists()
    data = json.loads(output_file.read_text())
    assert data["framework"] == "OWASP"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "report.csv"
    results = [{"id": "A01", "title": "Test", "risk": "CRITICAL", "status": "PASS", "notes": ""}]

    export_csv(results, str(output_file))

    assert output_file.exists()
    content = output_file.read_text()
    assert "A01,Test,CRITICAL,PASS," in content

def test_export_html(tmp_path):
    output_file = tmp_path / "report.html"
    results = [
        {"id": "A01", "title": "Test1", "risk": "CRITICAL", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Test2", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "A03", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]

    export_html(results, "OWASP", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()
    content = output_file.read_text()
    assert "<title>Audit Report</title>" in content
    assert "OWASP" in content
    assert "Score: <strong>33.3%</strong>" in content
    assert "A01" in content
    assert "A02" in content
    assert "A03" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content
