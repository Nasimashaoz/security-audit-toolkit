import pytest
import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

@pytest.fixture
def sample_results():
    return [
        {
            "id": "A01",
            "title": "Broken Access Control",
            "risk": "HIGH",
            "status": "PASS",
            "notes": "All good"
        },
        {
            "id": "A02",
            "title": "Cryptographic Failures",
            "risk": "CRITICAL",
            "status": "FAIL",
            "notes": "Missing TLS"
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
    output_file = tmp_path / "test_output.json"
    framework = "OWASP"
    score = 80.5

    export_json(sample_results, framework, score, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        data = json.load(f)

    assert data["framework"] == framework
    assert data["score"] == score
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    output_file = tmp_path / "test_output.csv"

    export_csv(sample_results, str(output_file))

    assert output_file.exists()
    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == len(sample_results)
    for i, row in enumerate(rows):
        assert row["id"] == sample_results[i]["id"]
        assert row["title"] == sample_results[i]["title"]
        assert row["risk"] == sample_results[i]["risk"]
        assert row["status"] == sample_results[i]["status"]
        assert row["notes"] == sample_results[i]["notes"]

def test_export_html(tmp_path, sample_results):
    output_file = tmp_path / "test_output.html"
    framework = "OWASP"
    score = 80.5
    passed = 1
    failed = 1
    skipped = 1

    export_html(sample_results, framework, score, passed, failed, skipped, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        content = f.read()

    assert "<title>Audit Report</title>" in content
    assert f"<h2>{framework}</h2>" in content
    assert f"Score: <strong>{score}%</strong>" in content
    assert f"P:{passed} F:{failed} S:{skipped}" in content

    # Check that rows are rendered correctly
    assert "A01" in content
    assert "Broken Access Control" in content
    assert "HIGH" in content
    assert "PASS" in content
    assert "All good" in content

    assert "A02" in content
    assert "Cryptographic Failures" in content
    assert "CRITICAL" in content
    assert "FAIL" in content
    assert "Missing TLS" in content

    assert "A03" in content
    assert "SKIP" in content
