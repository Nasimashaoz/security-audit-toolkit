import json
import csv
from pathlib import Path
import pytest
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary, console

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "testfw.json"
    fw_data = {"framework": "Test FW", "items": [{"id": "1", "title": "Test"}]}
    fw_path.write_text(json.dumps(fw_data))

    loaded = load_checklist(tmp_path, "testfw")
    assert loaded == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")

def test_export_json(tmp_path):
    output = tmp_path / "out.json"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "Test Framework", 100.0, str(output))

    assert output.exists()
    data = json.loads(output.read_text())
    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    output = tmp_path / "out.csv"
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_csv(results, str(output))

    assert output.exists()
    with open(output, newline='') as f:
        reader = list(csv.DictReader(f))
    assert len(reader) == 1
    assert reader[0]["id"] == "1"

def test_export_html(tmp_path):
    output = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test2", "risk": "LOW", "status": "FAIL", "notes": "fail"},
        {"id": "3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "Test Framework", 50.0, 1, 1, 1, str(output))

    assert output.exists()
    html = output.read_text()
    assert "Test Framework" in html
    assert "Score: <strong>50.0%</strong>" in html
    assert "P:1 F:1 S:1" in html

def test_print_header():
    with console.capture() as capture:
        print_header("1.0.0")
    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output

def test_print_item():
    item = {"id": "ID1", "title": "Test Title", "risk": "CRITICAL", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] ID1 - Test Title" in output
    assert "Risk: CRITICAL" in output
    assert "Desc" in output

    # Test fallback risk
    item_no_risk = {"id": "ID2", "title": "Test2"}
    with console.capture() as capture:
        print_item(2, item_no_risk)
    output = capture.get()
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(2, 1, 0, 66.7)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 2" in output
    assert "Failed : 1" in output
    assert "Skipped: 0" in output
    assert "Score  : 66.7%" in output
