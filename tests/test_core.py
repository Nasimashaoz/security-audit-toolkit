import json
import csv
from pathlib import Path
import pytest
from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary, console
from core.exporter import export_json, export_csv, export_html


def test_get_available_frameworks(tmp_path):
    # Setup dummy frameworks
    (tmp_path / "test_fw1.json").write_text("{}")
    (tmp_path / "test_fw2.json").write_text("{}")

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test_fw1", "test_fw2"}


def test_load_checklist_success(tmp_path):
    fw_data = {"framework": "Test FW", "items": []}
    (tmp_path / "test.json").write_text(json.dumps(fw_data))

    data = load_checklist(tmp_path, "test")
    assert data == fw_data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")


def test_display_print_header():
    with console.capture() as capture:
        print_header("1.0.0")

    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output


def test_display_print_item():
    item = {"id": "A01", "title": "Test Title", "risk": "CRITICAL", "description": "Test Desc"}
    with console.capture() as capture:
        print_item(1, item)

    output = capture.get()
    assert "[1] A01 - Test Title" in output
    assert "CRITICAL" in output
    assert "Test Desc" in output


def test_display_print_item_default_risk():
    item = {"id": "A01", "title": "Test Title"}
    with console.capture() as capture:
        print_item(1, item)

    output = capture.get()
    assert "MEDIUM" in output


def test_display_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 80.5)

    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "10" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "Score  : 80.5%" in output


def test_export_json(tmp_path):
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"
    export_json(results, "TestFW", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "TestFW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data


def test_export_csv(tmp_path):
    results = [{"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": "n"}]
    out_file = tmp_path / "out.csv"
    export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0]["id"] == "1"
        assert reader[0]["title"] == "T1"
        assert reader[0]["risk"] == "LOW"
        assert reader[0]["status"] == "PASS"
        assert reader[0]["notes"] == "n"


def test_export_html(tmp_path):
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "out.html"
    export_html(results, "TestFW", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    html = out_file.read_text()
    assert "TestFW" in html
    assert "33.3%" in html
    assert "PASS" in html
    assert "FAIL" in html
    assert "SKIP" in html
    assert "<td>1</td><td>T1</td>" in html
