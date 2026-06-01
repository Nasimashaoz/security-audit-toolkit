import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    output = tmp_path / "test.json"

    export_json(results, "Test FW", 100.0, str(output))

    assert output.exists()
    data = json.loads(output.read_text())
    assert data["framework"] == "Test FW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": "No notes"}]
    output = tmp_path / "test.csv"

    export_csv(results, str(output))

    assert output.exists()
    content = output.read_text()
    assert "id,title,risk,status,notes" in content
    assert "1,Test,HIGH,PASS,No notes" in content

def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "Test Pass", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test Fail", "risk": "LOW", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "Test Skip", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    output = tmp_path / "test.html"

    export_html(results, "Test FW", 33.3, 1, 1, 1, str(output))

    assert output.exists()
    content = output.read_text()
    assert "Test FW" in content
    assert "33.3%" in content
    assert "P:1 F:1 S:1" in content
    assert "<td style='color:green'>PASS</td>" in content
    assert "<td style='color:red'>FAIL</td>" in content
    assert "<td style='color:gray'>SKIP</td>" in content
