import pytest
import json
import csv
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {"id": "T1", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "Fix this"},
        {"id": "T2", "title": "Test 2", "risk": "LOW", "status": "PASS", "notes": ""}
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "out.json"
    export_json(sample_results, "TEST_FW", 50.0, str(out_file))

    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "TEST_FW"
    assert data["score"] == 50.0
    assert len(data["results"]) == 2
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "out.csv"
    export_csv(sample_results, str(out_file))

    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 2
    assert rows[0]["id"] == "T1"
    assert rows[0]["status"] == "FAIL"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "out.html"
    export_html(sample_results, "TEST_FW", 50.0, 1, 1, 0, str(out_file))

    with open(out_file) as f:
        html = f.read()
    assert "<title>Audit Report</title>" in html
    assert "TEST_FW" in html
    assert "50.0%" in html
    assert "P:1 F:1 S:0" in html
    assert "<td>T1</td>" in html
    assert ">FAIL</td>" in html
    assert "color:red" in html
    assert "color:green" in html
