import json
import csv
from pathlib import Path

from core.exporter import export_json, export_csv, export_html

sample_results = [
    {"id": "A01", "title": "Access Control", "risk": "HIGH", "status": "FAIL", "notes": "Missing checks"},
    {"id": "A02", "title": "Crypto Failures", "risk": "CRITICAL", "status": "PASS", "notes": ""},
    {"id": "A03", "title": "Injection", "risk": "HIGH", "status": "SKIP", "notes": "N/A"}
]


def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    export_json(sample_results, "OWASP", 33.3, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        data = json.load(f)

    assert data["framework"] == "OWASP"
    assert data["score"] == 33.3
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "A01"
    assert "timestamp" in data


def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    export_csv(sample_results, str(output_file))

    assert output_file.exists()
    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[0]["title"] == "Access Control"
    assert rows[0]["risk"] == "HIGH"
    assert rows[0]["status"] == "FAIL"
    assert rows[0]["notes"] == "Missing checks"


def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    export_html(sample_results, "OWASP", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        html = f.read()

    assert "<title>Audit Report</title>" in html
    assert "<h2>OWASP</h2>" in html
    assert "Score: <strong>33.3%</strong>" in html
    assert "P:1 F:1 S:1" in html
    assert "<td>A01</td><td>Access Control</td><td>HIGH</td><td style='color:red'>FAIL</td><td>Missing checks</td>" in html
    assert "<td>A02</td><td>Crypto Failures</td><td>CRITICAL</td><td style='color:green'>PASS</td><td></td>" in html
    assert "<td>A03</td><td>Injection</td><td>HIGH</td><td style='color:gray'>SKIP</td><td>N/A</td>" in html
