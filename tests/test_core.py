import pytest
from pathlib import Path
from rich.console import Console

from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary, console

def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks dir
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    import json
    fw_file = tmp_path / "valid.json"
    data = {"framework": "Valid", "items": []}
    with open(fw_file, "w") as f:
        json.dump(data, f)

    result = load_checklist(tmp_path, "valid")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")

def test_print_header():
    with console.capture() as capture:
        print_header("1.0.0")
    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output

def test_print_item():
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Failures in access control."
    }
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A01 - Broken Access Control" in output
    assert "Risk: CRITICAL" in output
    assert "Failures in access control." in output

def test_print_item_default_risk():
    item = {
        "id": "A02",
        "title": "Cryptographic Failures"
    }
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(passed=5, failed=2, skipped=3, score=50.0)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 3" in output
    assert "Score  : 50.0%" in output

from core.exporter import export_json, export_csv, export_html
import json
import csv

def test_export_json(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"
    export_json(results, "TestFW", 100.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "TestFW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.csv"
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["id"] == "1"
    assert rows[0]["title"] == "Test"
    assert rows[0]["status"] == "PASS"

def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "Test1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "out.html"
    export_html(results, "TestFW", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()

    assert "TestFW" in html
    assert "33.3%" in html
    assert "Test1" in html
    assert "color:green'>PASS" in html
    assert "color:red'>FAIL" in html
    assert "color:gray'>SKIP" in html
