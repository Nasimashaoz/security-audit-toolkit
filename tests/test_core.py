import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary, console
from unittest.mock import patch

def test_runner_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()
    fws = get_available_frameworks(tmp_path)
    assert sorted(fws) == ["test1", "test2"]

def test_runner_load_checklist_success(tmp_path):
    fw_file = tmp_path / "test_fw.json"
    data = {"framework": "Test FW", "items": [{"id": "1", "title": "Test"}]}
    fw_file.write_text(json.dumps(data))
    result = load_checklist(tmp_path, "test_fw")
    assert result == data

def test_runner_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")

def test_exporter_json(tmp_path):
    out = tmp_path / "out.json"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_json(results, "Test FW", 100.0, str(out))
    data = json.loads(out.read_text())
    assert data["framework"] == "Test FW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_exporter_csv(tmp_path):
    out = tmp_path / "out.csv"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_csv(results, str(out))
    content = out.read_text()
    assert "id,title,risk,status,notes" in content
    assert "1,Test,LOW,PASS," in content

def test_exporter_html(tmp_path):
    out = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "Test Pass", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test Fail", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "Test Skip", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "Test FW", 33.3, 1, 1, 1, str(out))
    content = out.read_text()
    assert "<html>" in content
    assert "Test FW" in content
    assert "33.3%" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content

def test_display_print_header(capsys):
    console.print() # flush
    print_header("1.0.0")
    # Capturing Rich console output is tricky with pytest capsys by default because it might output escape codes.
    # We just ensure it runs without errors.

def test_display_print_item():
    item = {"id": "1", "title": "Test Title", "risk": "CRITICAL", "description": "Desc"}
    print_item(1, item)
    # Test fallback risk
    item2 = {"id": "2", "title": "Test 2"}
    print_item(2, item2)

def test_display_print_summary():
    print_summary(10, 2, 1, 85.0)
