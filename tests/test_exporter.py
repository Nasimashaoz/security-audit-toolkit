import pytest
import json
import csv
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "A01", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Test 2", "risk": "CRITICAL", "status": "FAIL", "notes": "Failed it"},
        {"id": "A03", "title": "Test 3", "risk": "LOW", "status": "SKIP", "notes": ""}
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "export.json"
    export_json(sample_results, "TEST_FW", 33.3, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "TEST_FW"
    assert data["score"] == 33.3
    assert len(data["results"]) == 3
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "export.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[1]["status"] == "FAIL"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "export.html"
    export_html(sample_results, "TEST_FW", 33.3, passed=1, failed=1, skipped=1, output=str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()
    assert "<title>Audit Report</title>" in html
    assert "TEST_FW" in html
    assert "33.3%" in html
    assert "Test 1" in html
    assert "Failed it" in html
