import json
import csv
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "A01", "title": "Access", "risk": "HIGH", "status": "FAIL", "notes": "Oops"},
    {"id": "A02", "title": "Crypto", "risk": "CRITICAL", "status": "PASS", "notes": ""},
    {"id": "A03", "title": "Skip", "risk": "LOW", "status": "SKIP", "notes": "N/A"},
]

def test_export_json(tmp_path):
    output = tmp_path / "out.json"
    export_json(results, "OWASP", 50.0, str(output))
    assert output.exists()

    with open(output) as f:
        data = json.load(f)
        assert data["framework"] == "OWASP"
        assert data["score"] == 50.0
        assert len(data["results"]) == 3
        assert "timestamp" in data

def test_export_csv(tmp_path):
    output = tmp_path / "out.csv"
    export_csv(results, str(output))
    assert output.exists()

    with open(output, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 3
        assert rows[0]["id"] == "A01"
        assert rows[0]["status"] == "FAIL"

def test_export_html(tmp_path):
    output = tmp_path / "out.html"
    export_html(results, "NIST", 100.0, 1, 0, 0, str(output))
    assert output.exists()

    with open(output) as f:
        html = f.read()
        assert "Security Audit Report" in html
        assert "NIST" in html
        assert "100.0%" in html
        assert "P:1 F:0 S:0" in html
        assert "A01" in html
        assert "style='color:red'" in html # FAIL
        assert "style='color:green'" in html # PASS
        assert "style='color:gray'" in html # SKIP
