import json
import csv
from pathlib import Path
import pytest

from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary, console
from core.exporter import export_json, export_csv, export_html

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "notjson.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "test_fw.json"
    fw_data = {"framework": "Test FW", "items": [{"id": "T1", "title": "Test"}]}
    with open(fw_path, "w") as f:
        json.dump(fw_data, f)

    loaded = load_checklist(tmp_path, "test_fw")
    assert loaded == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing_fw")

def test_print_header():
    with console.capture() as capture:
        print_header("1.0.0")
    assert "Security Audit Toolkit v1.0.0" in capture.get()

def test_print_item():
    item = {"id": "ID-1", "title": "Test Item", "risk": "CRITICAL", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] ID-1 - Test Item" in output
    assert "Risk: CRITICAL" in output
    assert "Desc" in output

def test_print_item_default_risk():
    item = {"id": "ID-2", "title": "Test Item 2"}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 5, 2, 85.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 5" in output
    assert "Skipped: 2" in output
    assert "Score  : 85.5%" in output

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "1", "status": "PASS"}]
    export_json(results, "Test Framework", 100.0, str(out_file))

    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": "good"}]
    export_csv(results, str(out_file))

    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["id"] == "1"
    assert rows[0]["status"] == "PASS"

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": "ok"},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "Test Framework", 33.3, 1, 1, 1, str(out_file))

    with open(out_file) as f:
        html = f.read()
    assert "Test Framework" in html
    assert "Score: <strong>33.3%</strong> | P:1 F:1 S:1" in html
    assert ">PASS</td>" in html
    assert "color:green" in html
    assert ">FAIL</td>" in html
    assert "color:red" in html
    assert ">SKIP</td>" in html
    assert "color:gray" in html
