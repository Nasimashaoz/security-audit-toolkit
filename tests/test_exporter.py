import pytest
import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "A1", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": "note 1"},
        {"id": "A2", "title": "Test 2", "risk": "LOW", "status": "FAIL", "notes": "note 2"}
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
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 2
    assert rows[0]["id"] == "A1"
    assert rows[0]["status"] == "PASS"


def test_export_html(tmp_path, sample_results):
    output_file = tmp_path / "output.html"
    export_html(sample_results, "Test Framework", 50.0, 1, 1, 0, str(output_file))

    assert output_file.exists()
    content = output_file.read_text()

    assert "Test Framework" in content
    assert "50.0%" in content
    assert "A1" in content
    assert "Test 1" in content
    assert "PASS" in content
    assert "A2" in content
    assert "FAIL" in content
