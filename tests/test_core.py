import pytest
import json
from pathlib import Path
import core.runner

def test_runner_get_available_frameworks(tmp_path):
    # Setup mock frameworks dir
    (tmp_path / "fw1.json").write_text("{}")
    (tmp_path / "fw2.json").write_text("{}")
    (tmp_path / "notjson.txt").write_text("hello")

    frameworks = core.runner.get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_runner_load_checklist(tmp_path):
    data = {"framework": "test", "items": []}
    (tmp_path / "test.json").write_text(json.dumps(data))

    loaded = core.runner.load_checklist(tmp_path, "test")
    assert loaded == data

def test_runner_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        core.runner.load_checklist(tmp_path, "doesnotexist")

import core.display
from rich.console import Console

def test_display_print_header():
    console = core.display.console
    with console.capture() as capture:
        core.display.print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_display_print_item():
    console = core.display.console
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Ensure access is secure."
    }
    with console.capture() as capture:
        core.display.print_item(1, item)
    output = capture.get()
    assert "[1] A01 - Broken Access Control" in output
    assert "Risk: CRITICAL" in output
    assert "Ensure access is secure." in output

def test_display_print_item_default_risk():
    console = core.display.console
    item = {
        "id": "A02",
        "title": "Crypto Failures"
    }
    with console.capture() as capture:
        core.display.print_item(2, item)
    output = capture.get()
    assert "[2] A02 - Crypto Failures" in output
    assert "Risk: MEDIUM" in output

def test_display_print_summary():
    console = core.display.console
    with console.capture() as capture:
        core.display.print_summary(passed=10, failed=2, skipped=1, score=85.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed :" in output and "10" in output
    assert "Failed :" in output and "2" in output
    assert "Skipped:" in output and "1" in output
    assert "Score  : 85.5%" in output


import core.exporter
import csv

def test_exporter_json(tmp_path):
    results = [{"id": "A1", "status": "PASS"}]
    out_file = tmp_path / "out.json"
    core.exporter.export_json(results, "OWASP", 100.0, str(out_file))

    data = json.loads(out_file.read_text())
    assert data["framework"] == "OWASP"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data

def test_exporter_csv(tmp_path):
    results = [{"id": "A1", "title": "T1", "risk": "HIGH", "status": "FAIL", "notes": "bad"}]
    out_file = tmp_path / "out.csv"
    core.exporter.export_csv(results, str(out_file))

    with open(out_file, newline="") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0]["id"] == "A1"
        assert reader[0]["title"] == "T1"
        assert reader[0]["status"] == "FAIL"

def test_exporter_html(tmp_path):
    results = [
        {"id": "A1", "title": "T1", "risk": "HIGH", "status": "FAIL", "notes": "n1"},
        {"id": "A2", "title": "T2", "risk": "LOW", "status": "PASS", "notes": "n2"},
        {"id": "A3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": "n3"}
    ]
    out_file = tmp_path / "out.html"
    core.exporter.export_html(results, "ISO27001", 50.0, 1, 1, 1, str(out_file))

    html = out_file.read_text()
    assert "ISO27001" in html
    assert "Score: <strong>50.0%</strong>" in html
    assert "P:1 F:1 S:1" in html
    assert "color:red" in html
    assert "color:green" in html
    assert "color:gray" in html
