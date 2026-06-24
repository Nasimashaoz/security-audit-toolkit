import pytest
import json
import csv
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "1", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test 2", "risk": "MEDIUM", "status": "FAIL", "notes": "Oops"}
    ]

def test_export_json(tmp_path, sample_results):
    output = tmp_path / "out.json"
    export_json(sample_results, "TEST", 50.0, str(output))

    assert output.exists()
    with open(output) as f:
        data = json.load(f)
    assert data["framework"] == "TEST"
    assert data["score"] == 50.0
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    output = tmp_path / "out.csv"
    export_csv(sample_results, str(output))

    assert output.exists()
    with open(output, newline="") as f:
        reader = list(csv.DictReader(f))
    assert len(reader) == 2
    assert reader[0]["id"] == "1"
    assert reader[1]["status"] == "FAIL"

def test_export_html(tmp_path, sample_results):
    output = tmp_path / "out.html"
    export_html(sample_results, "TEST", 50.0, 1, 1, 0, str(output))

    assert output.exists()
    content = output.read_text()
    assert "<title>Audit Report</title>" in content
    assert "<h2>TEST</h2>" in content
    assert "<strong>50.0%</strong>" in content
    assert "Test 1" in content
    assert "Test 2" in content
