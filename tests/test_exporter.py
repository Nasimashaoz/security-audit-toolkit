import json
import csv
from pathlib import Path
from core.exporter import export_json, export_csv, export_html

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_json(results, "TestFW", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "TestFW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": "ok"}]
    export_csv(results, str(out_file))

    assert out_file.exists()
    content = out_file.read_text().strip().split('\n')
    assert len(content) == 2
    assert content[0] == "id,title,risk,status,notes"
    assert content[1] == "1,T,LOW,PASS,ok"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": "ok"}]
    export_html(results, "TestFW", 100.0, 1, 0, 0, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "TestFW" in content
    assert "100.0%" in content
    assert "<td>1</td><td>T</td><td>LOW</td><td style='color:green'>PASS</td><td>ok</td>" in content

    # Test FAIL status coloring
    out_file_fail = tmp_path / "out_fail.html"
    results_fail = [{"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"}]
    export_html(results_fail, "TestFW", 0.0, 0, 1, 0, str(out_file_fail))
    content_fail = out_file_fail.read_text()
    assert "<td style='color:red'>FAIL</td>" in content_fail

    # Test SKIP status coloring
    out_file_skip = tmp_path / "out_skip.html"
    results_skip = [{"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": "skip"}]
    export_html(results_skip, "TestFW", 0.0, 0, 0, 1, str(out_file_skip))
    content_skip = out_file_skip.read_text()
    assert "<td style='color:gray'>SKIP</td>" in content_skip
