import json
import csv
from core.exporter import export_json, export_csv, export_html

results = [
    {"id": "A01", "title": "Access Control", "risk": "CRITICAL", "status": "FAIL", "notes": "Fix this"},
    {"id": "A02", "title": "Good Check", "risk": "LOW", "status": "PASS", "notes": ""},
    {"id": "A03", "title": "Skip Check", "risk": "MEDIUM", "status": "SKIP", "notes": "NA"},
]

def test_export_json(tmp_path):
    out_file = tmp_path / "report.json"
    export_json(results, "OWASP Top 10", 33.3, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "OWASP Top 10"
    assert data["score"] == 33.3
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "A01"
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "report.csv"
    export_csv(results, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "id,title,risk,status,notes" in content
    assert "A01,Access Control,CRITICAL,FAIL,Fix this" in content
    assert "A02,Good Check,LOW,PASS," in content

def test_export_html(tmp_path):
    out_file = tmp_path / "report.html"
    export_html(results, "OWASP Top 10", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "Security Audit Report" in content
    assert "OWASP Top 10" in content
    assert "33.3%" in content
    assert "P:1" in content
    assert "F:1" in content
    assert "S:1" in content
    assert "<td>A01</td>" in content
    assert "<td>Access Control</td>" in content
    assert "color:red'>FAIL</td>" in content
    assert "color:green'>PASS</td>" in content
    assert "color:gray'>SKIP</td>" in content
