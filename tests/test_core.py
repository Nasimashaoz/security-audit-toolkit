import json
import csv
import pytest
from pathlib import Path

from core.runner import load_checklist, get_available_frameworks
from core.display import print_header, print_item, print_summary, console
from core.exporter import export_json, export_csv, export_html


def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").write_text("{}")
    (tmp_path / "test2.json").write_text("{}")
    (tmp_path / "not_json.txt").write_text("")

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist(tmp_path):
    data = {"framework": "test_fw", "items": []}
    (tmp_path / "test.json").write_text(json.dumps(data))

    loaded = load_checklist(tmp_path, "test")
    assert loaded == data

    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "non_existent")

def test_print_header():
    with console.capture() as capture:
        print_header("1.0.0")
    assert "Security Audit Toolkit v1.0.0" in capture.get()

def test_print_item():
    item = {"id": "T1", "title": "Test Title", "risk": "HIGH", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] T1 - Test Title" in output
    assert "Risk: HIGH" in output
    assert "Desc" in output

def test_print_item_default_risk():
    item = {"id": "T2", "title": "Default Risk"}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 80.5)
    output = capture.get()
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 80.5%" in output

def test_export_json(tmp_path):
    out_file = tmp_path / "audit.json"
    results = [{"id": "1", "status": "PASS"}]

    export_json(results, "TestFW", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "TestFW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "audit.csv"
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": "ok"}]

    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0] == results[0]

def test_export_html(tmp_path):
    out_file = tmp_path / "audit.html"
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"}
    ]

    export_html(results, "TestFW", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "<title>Audit Report</title>" in content
    assert "<h2>TestFW</h2>" in content
    assert "<strong>50.0%</strong> | P:1 F:1 S:0" in content
    assert "<td>T1</td>" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
