import pytest
import json
import csv
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {
            "id": "A01",
            "title": "Broken Access Control",
            "risk": "CRITICAL",
            "status": "PASS",
            "notes": "Looks good"
        },
        {
            "id": "A02",
            "title": "Cryptographic Failures",
            "risk": "HIGH",
            "status": "FAIL",
            "notes": "Needs fixing"
        },
        {
            "id": "A03",
            "title": "Injection",
            "risk": "MEDIUM",
            "status": "SKIP",
            "notes": ""
        }
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "test_export.json"
    export_json(sample_results, "Test Framework", 66.7, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "Test Framework"
    assert data["score"] == 66.7
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "test_export.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[0]["status"] == "PASS"
    assert rows[1]["id"] == "A02"
    assert rows[1]["status"] == "FAIL"
    assert rows[1]["notes"] == "Needs fixing"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "test_export.html"
    export_html(sample_results, "Test Framework", 66.7, 1, 1, 1, str(out_file))

    assert out_file.exists()
    html_content = out_file.read_text()

    assert "<title>Audit Report</title>" in html_content
    assert "<h2>Test Framework</h2>" in html_content
    assert "Score: <strong>66.7%</strong>" in html_content
    assert "P:1 F:1 S:1" in html_content
    assert "<td>A01</td>" in html_content
    assert ">PASS</td>" in html_content
    assert ">FAIL</td>" in html_content
    assert ">SKIP</td>" in html_content
