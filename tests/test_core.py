import pytest
import json
import csv
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary, console

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert sorted(frameworks) == ["fw1", "fw2"]

def test_load_checklist_success(tmp_path):
    data = {"framework": "Test"}
    path = tmp_path / "testfw.json"
    path.write_text(json.dumps(data))

    result = load_checklist(tmp_path, "testfw")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")

def test_export_json(tmp_path):
    output_path = tmp_path / "output.json"
    results = [{"id": "1", "status": "PASS"}]

    export_json(results, "TestFW", 100.0, str(output_path))

    assert output_path.exists()
    content = json.loads(output_path.read_text())
    assert content["framework"] == "TestFW"
    assert content["score"] == 100.0
    assert content["results"] == results
    assert "timestamp" in content

def test_export_csv(tmp_path):
    output_path = tmp_path / "output.csv"
    results = [
        {"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": "n1"},
        {"id": "2", "title": "T2", "risk": "LOW", "status": "FAIL", "notes": "n2"}
    ]

    export_csv(results, str(output_path))

    assert output_path.exists()
    with open(output_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 2
    assert rows[0]["id"] == "1"
    assert rows[1]["status"] == "FAIL"

def test_export_html(tmp_path):
    output_path = tmp_path / "output.html"
    results = [
        {"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": "n1"},
        {"id": "2", "title": "T2", "risk": "LOW", "status": "FAIL", "notes": "n2"},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]

    export_html(results, "TestFW", 80.5, 1, 1, 1, str(output_path))

    assert output_path.exists()
    content = output_path.read_text()

    assert "Security Audit Report" in content
    assert "TestFW" in content
    assert "80.5%" in content
    assert "T1" in content
    assert "T2" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {"id": "A1", "title": "Test Title", "risk": "HIGH", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A1 - Test Title" in output
    assert "Risk: HIGH" in output
    assert "Desc" in output

def test_print_item_default_risk():
    item = {"id": "A2", "title": "Default Risk"}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 85.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 85.5%" in output
