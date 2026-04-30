import pytest
import os
import tempfile
import json
import csv
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "A01", "title": "Test Title 1", "risk": "HIGH", "status": "FAIL", "notes": "Test notes 1"},
        {"id": "A02", "title": "Test Title 2", "risk": "LOW", "status": "PASS", "notes": "Test notes 2"},
        {"id": "A03", "title": "Test Title 3", "risk": "MEDIUM", "status": "SKIP", "notes": ""},
    ]

def test_export_json(sample_results):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as f:
        output_path = f.name

    try:
        export_json(sample_results, "TEST_FRAMEWORK", 80.5, output_path)
        with open(output_path, "r") as f:
            data = json.load(f)
        assert data["framework"] == "TEST_FRAMEWORK"
        assert data["score"] == 80.5
        assert len(data["results"]) == 3
        assert data["results"][0]["id"] == "A01"
        assert "timestamp" in data
    finally:
        os.remove(output_path)

def test_export_csv(sample_results):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as f:
        output_path = f.name

    try:
        export_csv(sample_results, output_path)
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        assert len(rows) == 3
        assert rows[0]["id"] == "A01"
        assert rows[0]["title"] == "Test Title 1"
        assert rows[1]["status"] == "PASS"
    finally:
        os.remove(output_path)

def test_export_html(sample_results):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as f:
        output_path = f.name

    try:
        export_html(sample_results, "TEST_FRAMEWORK", 80.5, 1, 1, 1, output_path)
        with open(output_path, "r") as f:
            html = f.read()
        assert "TEST_FRAMEWORK" in html
        assert "80.5%" in html
        assert "A01" in html
        assert "A02" in html
        assert "A03" in html
        assert "FAIL" in html
        assert "PASS" in html
        assert "SKIP" in html
    finally:
        os.remove(output_path)
