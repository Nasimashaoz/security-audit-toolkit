import json
import csv
from core.exporter import export_json, export_csv, export_html


def test_export_json(tmp_path):
    output = tmp_path / "report.json"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "OWASP", 100.0, str(output))

    assert output.exists()
    data = json.loads(output.read_text())
    assert data["framework"] == "OWASP"
    assert data["score"] == 100.0
    assert len(data["results"]) == 1
    assert data["results"][0]["id"] == "1"


def test_export_csv(tmp_path):
    output = tmp_path / "report.csv"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": "good"}]
    export_csv(results, str(output))

    assert output.exists()
    with open(output, "r") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "1"
        assert rows[0]["notes"] == "good"


def test_export_html(tmp_path):
    output = tmp_path / "report.html"
    results = [
        {"id": "1", "title": "Test1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test2", "risk": "MEDIUM", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "Test3", "risk": "LOW", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "OWASP", 33.3, 1, 1, 1, str(output))

    assert output.exists()
    content = output.read_text()
    assert "OWASP" in content
    assert "33.3%" in content
    assert "Test1" in content
    assert "green" in content
    assert "red" in content
    assert "gray" in content
