import pytest
import os
import json
import csv
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "1", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test 2", "risk": "MEDIUM", "status": "FAIL", "notes": "Failed due to reason"}
    ]

def test_export_json(tmp_path, sample_results):
    output_file = tmp_path / "test.json"
    export_json(sample_results, "Test Framework", 50.0, str(output_file))

    assert output_file.exists()
    with open(output_file, "r") as f:
        data = json.load(f)
        assert data["framework"] == "Test Framework"
        assert data["score"] == 50.0
        assert data["results"] == sample_results
        assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    output_file = tmp_path / "test.csv"
    export_csv(sample_results, str(output_file))

    assert output_file.exists()
    with open(output_file, "r", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["id"] == "1"
        assert rows[0]["status"] == "PASS"

def test_export_html(tmp_path, sample_results):
    output_file = tmp_path / "test.html"
    export_html(sample_results, "Test Framework", 50.0, 1, 1, 0, str(output_file))

    assert output_file.exists()
    with open(output_file, "r") as f:
        content = f.read()
        assert "Test Framework" in content
        assert "50.0%" in content
        assert "P:1 F:1 S:0" in content
        assert "Test 1" in content
        assert "Test 2" in content
