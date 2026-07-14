import json
import csv
import pytest
from pathlib import Path
from core import runner, display, exporter


def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    frameworks = runner.get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}


def test_load_checklist_success(tmp_path):
    data = {"framework": "Test", "items": [{"id": "1", "title": "Test Item"}]}
    fw_path = tmp_path / "test_fw.json"
    fw_path.write_text(json.dumps(data))

    loaded = runner.load_checklist(tmp_path, "test_fw")
    assert loaded == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(tmp_path, "missing_fw")


def test_export_json(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"
    exporter.export_json(results, "Test Framework", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "Test Framework"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data


def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.csv"
    exporter.export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "1"
        assert rows[0]["title"] == "Test"


def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "Test", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test2", "risk": "LOW", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "Test3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "out.html"
    exporter.export_html(results, "Test Framework", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "Test Framework" in content
    assert "33.3%" in content
    assert "<td>1</td>" in content
    assert "<td>Test2</td>" in content
    assert "<td style='color:red'>FAIL</td>" in content
    assert "<td style='color:gray'>SKIP</td>" in content


def test_print_header():
    with display.console.capture() as capture:
        display.print_header("1.2.3")
    assert "Security Audit Toolkit v1.2.3" in capture.get()


def test_print_item():
    item = {"id": "A1", "title": "Test Item", "risk": "CRITICAL", "description": "A description"}
    with display.console.capture() as capture:
        display.print_item(1, item)
    output = capture.get()
    assert "[1] A1 - Test Item" in output
    assert "Risk: CRITICAL" in output
    assert "A description" in output

def test_print_item_default_risk():
    item = {"id": "A1", "title": "Test Item"}
    with display.console.capture() as capture:
        display.print_item(1, item)
    output = capture.get()
    assert "Risk: MEDIUM" in output


def test_print_summary():
    with display.console.capture() as capture:
        display.print_summary(5, 2, 1, 62.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 62.5%" in output
