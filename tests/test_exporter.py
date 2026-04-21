import pytest
import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "A01", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Test 2", "risk": "CRITICAL", "status": "FAIL", "notes": "Issue"}
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "out.json"
    export_json(sample_results, "Test Framework", 50.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test Framework"
    assert data["score"] == 50.0
    assert len(data["results"]) == 2
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "out.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 2
    assert rows[0]["id"] == "A01"
    assert rows[1]["notes"] == "Issue"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "out.html"
    export_html(sample_results, "Test Framework", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "Test Framework" in content
    assert "50.0%" in content
    assert "A01" in content
    assert "A02" in content
    assert "Issue" in content
