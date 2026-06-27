import json
import csv
from core.exporter import export_json, export_csv, export_html

def get_dummy_results():
    return [
        {
            "id": "1",
            "title": "Test 1",
            "risk": "HIGH",
            "status": "PASS",
            "notes": "Passed test"
        },
        {
            "id": "2",
            "title": "Test 2",
            "risk": "LOW",
            "status": "FAIL",
            "notes": "Failed test"
        },
        {
            "id": "3",
            "title": "Test 3",
            "risk": "MEDIUM",
            "status": "SKIP",
            "notes": "Skipped test"
        }
    ]

def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    results = get_dummy_results()
    export_json(results, "OWASP", 80.0, str(output_file))

    with open(output_file) as f:
        data = json.load(f)

    assert data["framework"] == "OWASP"
    assert data["score"] == 80.0
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "1"
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    results = get_dummy_results()
    export_csv(results, str(output_file))

    with open(output_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "1"
    assert rows[0]["status"] == "PASS"

def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    results = get_dummy_results()
    export_html(results, "OWASP", 80.0, 1, 1, 1, str(output_file))

    with open(output_file) as f:
        content = f.read()

    assert "<title>Audit Report</title>" in content
    assert "<h2>OWASP</h2>" in content
    assert "Score: <strong>80.0%</strong>" in content
    assert "Test 1" in content
    assert "Passed test" in content
    assert "Failed test" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content
