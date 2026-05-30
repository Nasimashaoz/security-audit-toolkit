import json
import csv
from core import exporter


def test_export_json(tmp_path):
    output_path = tmp_path / "output.json"
    results = [{"id": "A01", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]

    exporter.export_json(results, "Test Framework", 100.0, str(output_path))

    assert output_path.exists()
    with open(output_path) as f:
        data = json.load(f)
    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data


def test_export_csv(tmp_path):
    output_path = tmp_path / "output.csv"
    results = [{"id": "A01", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": "my note"}]

    exporter.export_csv(results, str(output_path))

    assert output_path.exists()
    with open(output_path) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["id"] == "A01"
    assert rows[0]["title"] == "Test"
    assert rows[0]["risk"] == "HIGH"
    assert rows[0]["status"] == "PASS"
    assert rows[0]["notes"] == "my note"


def test_export_html(tmp_path):
    output_path = tmp_path / "output.html"
    results = [
        {"id": "A01", "title": "Pass Test", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A02", "title": "Fail Test", "risk": "CRITICAL", "status": "FAIL", "notes": "bad"},
        {"id": "A03", "title": "Skip Test", "risk": "LOW", "status": "SKIP", "notes": ""}
    ]

    exporter.export_html(results, "HTML Framework", 33.3, 1, 1, 1, str(output_path))

    assert output_path.exists()
    with open(output_path) as f:
        content = f.read()

    assert "HTML Framework" in content
    assert "33.3%" in content
    assert "P:1 F:1 S:1" in content
    assert "A01" in content
    assert "A02" in content
    assert "A03" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content
