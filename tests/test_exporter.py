import pytest
import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "A01", "title": "Access Control", "risk": "CRITICAL", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Crypto Fails", "risk": "HIGH", "status": "FAIL", "notes": "No TLS"},
        {"id": "A03", "title": "Injection", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "test.json"
    export_json(sample_results, "Test Framework", 33.3, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test Framework"
    assert data["score"] == 33.3
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "test.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[1]["notes"] == "No TLS"
    assert rows[2]["status"] == "SKIP"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "test.html"
    export_html(sample_results, "Test Framework", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()

    assert "<title>Audit Report</title>" in html
    assert "<h2>Test Framework</h2>" in html
    assert "Score: <strong>33.3%</strong>" in html
    assert "A01" in html
    assert "No TLS" in html
