import json
import csv
import pytest
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "1", "title": "Test 1", "risk": "HIGH", "status": "PASS", "notes": "OK"},
        {"id": "2", "title": "Test 2", "risk": "MEDIUM", "status": "FAIL", "notes": "Bad"},
        {"id": "3", "title": "Test 3", "risk": "LOW", "status": "SKIP", "notes": "N/A"},
    ]

def test_export_json(tmp_path, sample_results):
    output_file = tmp_path / "test.json"
    export_json(sample_results, "TEST_FW", 50.0, str(output_file))

    assert output_file.exists()
    with open(output_file, "r") as f:
        data = json.load(f)
        assert data["framework"] == "TEST_FW"
        assert data["score"] == 50.0
        assert data["results"] == sample_results
        assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    output_file = tmp_path / "test.csv"
    export_csv(sample_results, str(output_file))

    assert output_file.exists()
    with open(output_file, "r", newline="") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 3
        assert reader[0]["id"] == "1"
        assert reader[0]["title"] == "Test 1"
        assert reader[0]["risk"] == "HIGH"
        assert reader[0]["status"] == "PASS"
        assert reader[0]["notes"] == "OK"

def test_export_html(tmp_path, sample_results):
    output_file = tmp_path / "test.html"
    export_html(sample_results, "TEST_FW", 50.0, 1, 1, 1, str(output_file))

    assert output_file.exists()
    with open(output_file, "r") as f:
        html = f.read()
        assert "Security Audit Report" in html
        assert "TEST_FW" in html
        assert "50.0%" in html
        assert "Test 1" in html
        assert "Test 2" in html
        assert "Test 3" in html
        assert "green" in html
        assert "red" in html
        assert "gray" in html
