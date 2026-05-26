import pytest
import json
import csv
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "A01", "title": "Broken Access Control", "risk": "CRITICAL", "status": "FAIL", "notes": "No checks on /admin"},
        {"id": "A02", "title": "Cryptographic Failures", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A03", "title": "Injection", "risk": "HIGH", "status": "SKIP", "notes": "Not applicable"}
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "test_export.json"
    export_json(sample_results, "TEST_FRAMEWORK", 33.3, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "TEST_FRAMEWORK"
    assert data["score"] == 33.3
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "test_export.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[0]["status"] == "FAIL"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "test_export.html"
    export_html(sample_results, "TEST_FRAMEWORK", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()

    assert "TEST_FRAMEWORK" in html
    assert "33.3%" in html
    assert "A01" in html
    assert "Broken Access Control" in html
    assert "CRITICAL" in html
    assert "FAIL" in html
