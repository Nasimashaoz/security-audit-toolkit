import json
import csv
from core import exporter


def test_export_json(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"

    exporter.export_json(results, "OWASP", 100.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "OWASP"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data


def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": "good"}]
    out_file = tmp_path / "out.csv"

    exporter.export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["id"] == "1"
    assert rows[0]["title"] == "Test"
    assert rows[0]["risk"] == "LOW"
    assert rows[0]["status"] == "PASS"
    assert rows[0]["notes"] == "good"


def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "Test1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "out.html"

    exporter.export_html(results, "OWASP", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()

    assert "Security Audit Report" in html
    assert "OWASP" in html
    assert "33.3%" in html
    assert "P:1 F:1 S:1" in html

    # Check rows are present and colored
    assert "<td>Test1</td>" in html
    assert "color:green'>PASS" in html

    assert "<td>Test2</td>" in html
    assert "color:red'>FAIL" in html

    assert "<td>Test3</td>" in html
    assert "color:gray'>SKIP" in html
