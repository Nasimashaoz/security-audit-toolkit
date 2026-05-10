import json
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary
from core.exporter import export_json, export_csv, export_html
import tempfile
import os
import csv

def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks dir
    (tmp_path / "mock1.json").touch()
    (tmp_path / "mock2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"mock1", "mock2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "mock_fw.json"
    data = {"framework": "Mock Framework", "items": [{"id": "M01", "title": "Test"}]}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(tmp_path, "mock_fw")
    assert loaded["framework"] == "Mock Framework"
    assert len(loaded["items"]) == 1

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")

def test_display_helpers():
    # Calling these just to get coverage, verify they don't crash
    print_header("1.0")
    print_item(1, {"id": "1", "title": "test", "risk": "HIGH", "description": "desc"})
    print_item(2, {"id": "2", "title": "test", "risk": "UNKNOWN"})
    print_item(3, {"id": "3", "title": "test"}) # Default risk MEDIUM
    print_summary(10, 2, 1, 80.5)

def test_exporters(tmp_path):
    results = [
        {"id": "1", "title": "t1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "t2", "risk": "MEDIUM", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "t3", "risk": "LOW", "status": "SKIP", "notes": ""},
    ]

    json_path = tmp_path / "out.json"
    export_json(results, "fw", 50.0, str(json_path))
    assert json_path.exists()
    with open(json_path) as f:
        data = json.load(f)
        assert data["score"] == 50.0
        assert len(data["results"]) == 3

    csv_path = tmp_path / "out.csv"
    export_csv(results, str(csv_path))
    assert csv_path.exists()
    with open(csv_path) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 3
        assert rows[0]["id"] == "1"

    html_path = tmp_path / "out.html"
    export_html(results, "fw", 50.0, 1, 1, 1, str(html_path))
    assert html_path.exists()
    with open(html_path) as f:
        html = f.read()
        assert "50.0%" in html
        assert "t1" in html
        assert "FAIL" in html
