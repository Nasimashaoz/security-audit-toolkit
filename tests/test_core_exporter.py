import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "A01", "title": "Test 1", "risk": "CRITICAL", "status": "FAIL", "notes": "Fix this"},
    {"id": "A02", "title": "Test 2", "risk": "LOW", "status": "PASS", "notes": ""},
    {"id": "A03", "title": "Test 3", "risk": "MEDIUM", "status": "SKIP", "notes": "N/A"}
]

def test_export_json(tmp_path):
    output_file = tmp_path / "test.json"

    export_json(results, "Test Framework", 33.3, str(output_file))

    assert output_file.exists()

    with open(output_file) as f:
        data = json.load(f)

    assert data["framework"] == "Test Framework"
    assert data["score"] == 33.3
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "test.csv"

    export_csv(results, str(output_file))

    assert output_file.exists()

    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A01"
    assert rows[0]["status"] == "FAIL"
    assert rows[0]["notes"] == "Fix this"

def test_export_html(tmp_path):
    output_file = tmp_path / "test.html"

    export_html(results, "Test Framework", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()

    with open(output_file) as f:
        content = f.read()

    assert "Security Audit Report" in content
    assert "Test Framework" in content
    assert "33.3%" in content
    assert "P:1 F:1 S:1" in content

    # Check that rows are rendered correctly
    assert "<td>A01</td>" in content
    assert "<td>Test 1</td>" in content
    assert "<td>CRITICAL</td>" in content
    assert "<td style='color:red'>FAIL</td>" in content

    assert "<td style='color:green'>PASS</td>" in content
    assert "<td style='color:gray'>SKIP</td>" in content
