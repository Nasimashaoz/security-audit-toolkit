import pytest
from pathlib import Path
import json
import csv
from rich.console import Console

from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary
import core.display

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist(tmp_path):
    framework_file = tmp_path / "testfw.json"
    data = {"framework": "Test FW", "items": []}
    framework_file.write_text(json.dumps(data))

    loaded = load_checklist(tmp_path, "testfw")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missingfw")

def test_export_json(tmp_path):
    results = [{"id": "A1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"
    export_json(results, "Test Framework", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "A1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": "n"}]
    out_file = tmp_path / "out.csv"
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline='') as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0]["id"] == "A1"
        assert reader[0]["notes"] == "n"

def test_export_html(tmp_path):
    results = [
        {"id": "A1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "A2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "A3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "out.html"
    export_html(results, "Test Framework", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    html = out_file.read_text()
    assert "Test Framework" in html
    assert "33.3%" in html
    assert "P:1 F:1 S:1" in html
    assert "green'>PASS<" in html
    assert "red'>FAIL<" in html
    assert "gray'>SKIP<" in html

def test_print_header():
    console = Console()
    old_console = core.display.console
    core.display.console = console
    with console.capture() as capture:
        print_header("1.2.3")
    core.display.console = old_console
    assert "Security Audit Toolkit v1.2.3" in capture.get()

def test_print_item():
    console = Console()
    item = {"id": "A01", "title": "Broken Access Control", "risk": "CRITICAL", "description": "desc"}
    old_console = core.display.console
    core.display.console = console
    with console.capture() as capture:
        print_item(1, item)
    core.display.console = old_console
    output = capture.get()
    assert "[1] A01 - Broken Access Control" in output
    assert "Risk: CRITICAL" in output
    assert "desc" in output

def test_print_item_default_risk():
    console = Console()
    item = {"id": "A02", "title": "Insecure Design"}
    old_console = core.display.console
    core.display.console = console
    with console.capture() as capture:
        print_item(2, item)
    core.display.console = old_console
    output = capture.get()
    assert "[2] A02 - Insecure Design" in output
    assert "Risk: MEDIUM" in output

def test_print_summary():
    console = Console()
    old_console = core.display.console
    core.display.console = console
    with console.capture() as capture:
        print_summary(5, 2, 1, 62.5)
    core.display.console = old_console
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 62.5%" in output
