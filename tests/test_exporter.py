import json
import csv
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "A1", "title": "Test 1", "risk": "CRITICAL", "status": "PASS", "notes": "good"},
    {"id": "A2", "title": "Test 2", "risk": "LOW", "status": "FAIL", "notes": "bad"},
    {"id": "A3", "title": "Test 3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
]

def test_export_json(tmp_path):
    output = tmp_path / "out.json"
    export_json(results, "TestFW", 80.0, str(output))

    assert output.exists()
    with open(output) as f:
        data = json.load(f)
    assert data["framework"] == "TestFW"
    assert data["score"] == 80.0
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "A1"
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output = tmp_path / "out.csv"
    export_csv(results, str(output))

    assert output.exists()
    with open(output, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "A1"
    assert rows[0]["status"] == "PASS"

def test_export_html(tmp_path):
    output = tmp_path / "out.html"
    export_html(results, "TestFW", 80.0, 1, 1, 1, str(output))

    assert output.exists()
    with open(output) as f:
        content = f.read()

    assert "Audit Report" in content
    assert "TestFW" in content
    assert "Score: <strong>80.0%</strong>" in content
    assert "P:1 F:1 S:1" in content
    assert "<td>A1</td>" in content
    assert "<td>Test 1</td>" in content
    assert "color:green" in content
    assert "color:red" in content
    assert "color:gray" in content
