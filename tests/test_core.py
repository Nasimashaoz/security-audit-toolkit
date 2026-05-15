import pytest
import json
import csv
from pathlib import Path
from core import runner, display, exporter
from io import StringIO
from rich.console import Console

def test_runner_get_available_frameworks(tmp_path):
    assert runner.get_available_frameworks(tmp_path) == []

    (tmp_path / "f1.json").write_text("{}")
    (tmp_path / "f2.json").write_text("{}")
    (tmp_path / "not_json.txt").write_text("")

    frameworks = runner.get_available_frameworks(tmp_path)
    assert sorted(frameworks) == ["f1", "f2"]

def test_runner_load_checklist(tmp_path):
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(tmp_path, "nonexistent")

    (tmp_path / "testfw.json").write_text(json.dumps({"key": "value"}))
    data = runner.load_checklist(tmp_path, "testfw")
    assert data == {"key": "value"}

def test_display_print_header():
    display.console = Console(file=StringIO())
    display.print_header("1.2.3")
    output = display.console.file.getvalue()
    assert "Security Audit Toolkit v1.2.3" in output

def test_display_print_item():
    display.console = Console(file=StringIO())
    item = {"id": "ID1", "title": "Test Title", "risk": "CRITICAL", "description": "Test Desc"}
    display.print_item(1, item)
    output = display.console.file.getvalue()
    assert "[1] ID1 - Test Title" in output
    assert "Risk:" in output
    assert "CRITICAL" in output
    assert "Test Desc" in output

    # Test default risk
    display.console = Console(file=StringIO())
    item_no_risk = {"id": "ID2", "title": "Test Title 2"}
    display.print_item(2, item_no_risk)
    output2 = display.console.file.getvalue()
    assert "Risk:" in output2
    assert "MEDIUM" in output2

def test_display_print_summary():
    display.console = Console(file=StringIO())
    display.print_summary(10, 2, 1, 95.5)
    output = display.console.file.getvalue()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 95.5%" in output

def test_exporter_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "1", "status": "PASS"}]
    exporter.export_json(results, "Test FW", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "Test FW"
    assert data["score"] == 100.0
    assert "timestamp" in data
    assert data["results"] == results

def test_exporter_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""}]
    exporter.export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "1"
        assert rows[0]["status"] == "PASS"

def test_exporter_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    exporter.export_html(results, "Test FW HTML", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "Test FW HTML" in content
    assert "Score: <strong>33.3%</strong>" in content
    assert "<td>1</td><td>T1</td><td>LOW</td>" in content
    assert ">PASS</td>" in content
    assert ">FAIL</td>" in content
    assert ">SKIP</td>" in content
