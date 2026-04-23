import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

sample_results = [
    {"id": "A01", "title": "Broken Access Control", "risk": "HIGH", "status": "FAIL", "notes": "No checks on /admin"},
    {"id": "A02", "title": "Cryptographic Failures", "risk": "MEDIUM", "status": "PASS", "notes": ""}
]

def test_export_json(tmp_path):
    output = tmp_path / "out.json"
    export_json(sample_results, "OWASP", 50.0, str(output))

    assert output.exists()
    data = json.loads(output.read_text())
    assert data["framework"] == "OWASP"
    assert data["score"] == 50.0
    assert len(data["results"]) == 2
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output = tmp_path / "out.csv"
    export_csv(sample_results, str(output))

    assert output.exists()
    with open(output, newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["id"] == "A01"
        assert rows[0]["status"] == "FAIL"

def test_export_html(tmp_path):
    output = tmp_path / "out.html"
    export_html(sample_results, "OWASP", 50.0, 1, 1, 0, str(output))

    assert output.exists()
    content = output.read_text()
    assert "Audit Report" in content
    assert "OWASP" in content
    assert "50.0%" in content
    assert "Broken Access Control" in content
