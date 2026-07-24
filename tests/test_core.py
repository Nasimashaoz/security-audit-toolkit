import json
import csv
from pathlib import Path
import pytest
from core import runner
from core import display
from core import exporter

def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_fw.txt").touch()

    frameworks = runner.get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_data = {"framework": "test_fw", "items": [{"id": "1"}]}
    fw_path = tmp_path / "test_fw.json"
    with open(fw_path, "w") as f:
        json.dump(fw_data, f)

    loaded = runner.load_checklist(tmp_path, "test_fw")
    assert loaded == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(tmp_path, "nonexistent")

def test_print_header():
    from rich.console import Console
    console = Console()
    with console.capture() as capture:
        # Patch the display module's console to use the one we can capture
        display.console = console
        display.print_header("1.0.0")

    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output

def test_print_item():
    from rich.console import Console
    console = Console()
    with console.capture() as capture:
        display.console = console
        item = {"id": "A01", "title": "Test Title", "risk": "HIGH", "description": "Desc"}
        display.print_item(1, item)

    output = capture.get()
    assert "[1] A01 - Test Title" in output
    assert "Risk: HIGH" in output
    assert "Desc" in output

def test_print_summary():
    from rich.console import Console
    console = Console()
    with console.capture() as capture:
        display.console = console
        display.print_summary(10, 5, 2, 85.5)

    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 5" in output
    assert "Skipped: 2" in output
    assert "Score  : 85.5%" in output

def test_export_json(tmp_path):
    results = [{"id": "1", "status": "PASS"}]
    out_file = tmp_path / "out.json"
    exporter.export_json(results, "TEST", 100.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "TEST"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": "ok"}]
    out_file = tmp_path / "out.csv"
    exporter.export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0] == results[0]

def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": "ok"},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"}
    ]
    out_file = tmp_path / "out.html"
    exporter.export_html(results, "TEST_FW", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()

    assert "TEST_FW" in html
    assert "50.0%" in html
    assert "PASS" in html
    assert "FAIL" in html
    assert "T1" in html
    assert "T2" in html
