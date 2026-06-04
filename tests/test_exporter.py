import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

sample_results = [
    {"id": "A01", "title": "Broken Access Control", "risk": "HIGH", "status": "FAIL", "notes": "No auth check"},
    {"id": "A02", "title": "Cryptographic Failures", "risk": "MEDIUM", "status": "PASS", "notes": ""},
    {"id": "A03", "title": "Injection", "risk": "LOW", "status": "SKIP", "notes": "Not applicable"}
]

def test_export_json(tmp_path: Path):
    out_file = tmp_path / "test.json"
    export_json(sample_results, "OWASP", 33.3, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "OWASP"
    assert data["score"] == 33.3
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path: Path):
    out_file = tmp_path / "test.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0] == sample_results[0]
    assert rows[1] == sample_results[1]
    assert rows[2] == sample_results[2]

def test_export_html(tmp_path: Path):
    out_file = tmp_path / "test.html"
    export_html(sample_results, "OWASP", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()

    assert "Security Audit Report" in content
    assert "OWASP" in content
    assert "33.3%" in content
    assert "Broken Access Control" in content
    assert "Cryptographic Failures" in content
    assert "Injection" in content
    assert "color:red" in content
    assert "color:green" in content
    assert "color:gray" in content
