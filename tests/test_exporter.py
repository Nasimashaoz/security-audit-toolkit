import pytest
import os
import json
import csv
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "A01", "title": "Broken Access Control", "risk": "CRITICAL", "status": "FAIL", "notes": "Need fixes"}
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "test.json"
    export_json(sample_results, "OWASP Top 10", 0.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "OWASP Top 10"
        assert data["score"] == 0.0
        assert len(data["results"]) == 1
        assert data["results"][0]["id"] == "A01"

def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "test.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "A01"
        assert rows[0]["status"] == "FAIL"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "test.html"
    export_html(sample_results, "OWASP Top 10", 0.0, 0, 1, 0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()
        assert "OWASP Top 10" in html
        assert "A01" in html
        assert "Broken Access Control" in html
        assert "FAIL" in html
