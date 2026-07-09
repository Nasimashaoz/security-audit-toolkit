import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

SAMPLE_RESULTS = [
    {"id": "A01", "title": "Broken Access Control", "risk": "HIGH", "status": "FAIL", "notes": "Fix this"},
    {"id": "A02", "title": "Cryptographic Failures", "risk": "MEDIUM", "status": "PASS", "notes": ""}
]

def test_export_json(tmp_path):
    out_file = tmp_path / "export.json"
    export_json(SAMPLE_RESULTS, "OWASP", 50.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "OWASP"
        assert data["score"] == 50.0
        assert data["results"] == SAMPLE_RESULTS
        assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "export.csv"
    export_csv(SAMPLE_RESULTS, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 2
        assert reader[0]["id"] == "A01"
        assert reader[0]["status"] == "FAIL"

def test_export_html(tmp_path):
    out_file = tmp_path / "export.html"
    export_html(SAMPLE_RESULTS, "OWASP", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()
        assert "OWASP" in html
        assert "50.0%" in html
        assert "A01" in html
        assert "Broken Access Control" in html
        assert "FAIL" in html
        assert "color:red" in html
        assert "color:green" in html
