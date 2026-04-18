import pytest
import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "A01", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Test 2", "risk": "MEDIUM", "status": "FAIL", "notes": "Failed test"}
    ]

def test_export_json(tmp_path, sample_results):
    output_file = tmp_path / "output.json"
    export_json(sample_results, "Test Framework", 50.0, str(output_file))

    assert output_file.exists()

    with open(output_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test Framework"
    assert data["score"] == 50.0
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    output_file = tmp_path / "output.csv"
    export_csv(sample_results, str(output_file))

    assert output_file.exists()

    with open(output_file, newline='') as f:
        reader = list(csv.DictReader(f))

    assert len(reader) == 2
    assert reader[0]["id"] == "A01"
    assert reader[0]["status"] == "PASS"
    assert reader[1]["id"] == "A02"
    assert reader[1]["status"] == "FAIL"

def test_export_html(tmp_path, sample_results):
    output_file = tmp_path / "output.html"
    export_html(sample_results, "Test Framework", 50.0, 1, 1, 0, str(output_file))

    assert output_file.exists()

    content = output_file.read_text()

    assert "<title>Audit Report</title>" in content
    assert "Test Framework" in content
    assert "Score: <strong>50.0%</strong>" in content
    assert "A01" in content
    assert "A02" in content
    assert "PASS" in content
    assert "FAIL" in content
