import json
import pytest
from pathlib import Path
from core import runner, exporter, display
import csv

def test_runner_get_available_frameworks(tmp_path):
    # Setup dummy framework files
    (tmp_path / "test_fw1.json").touch()
    (tmp_path / "test_fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = runner.get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test_fw1", "test_fw2"}

def test_runner_load_checklist_success(tmp_path):
    data = {"framework": "Test", "items": [{"id": "1", "title": "Test Item"}]}
    fw_path = tmp_path / "test_fw.json"
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded_data = runner.load_checklist(tmp_path, "test_fw")
    assert loaded_data == data

def test_runner_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(tmp_path, "nonexistent")

def test_exporter_export_json(tmp_path):
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": ""}]
    out_file = tmp_path / "out.json"
    exporter.export_json(results, "Test Framework", 100.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "Test Framework"
        assert data["score"] == 100.0
        assert data["results"] == results
        assert "timestamp" in data

def test_exporter_export_csv(tmp_path):
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": "ok"}]
    out_file = tmp_path / "out.csv"
    exporter.export_csv(results, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "1"
        assert rows[0]["notes"] == "ok"

def test_exporter_export_html(tmp_path):
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": "ok"},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    out_file = tmp_path / "out.html"
    exporter.export_html(results, "Test Framework", 33.3, 1, 1, 1, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        html = f.read()
        assert "Test Framework" in html
        assert "Score: <strong>33.3%</strong>" in html
        assert "green'>PASS" in html
        assert "red'>FAIL" in html
        assert "gray'>SKIP" in html

def test_display_print_header(capsys):
    display.print_header("1.0.0")
    captured = capsys.readouterr()
    assert "Security Audit Toolkit v1.0.0" in captured.out

def test_display_print_item(capsys):
    item = {"id": "1", "title": "Test Title", "risk": "CRITICAL", "description": "Test Desc"}
    display.print_item(1, item)
    captured = capsys.readouterr()
    assert "[1] 1 - Test Title" in captured.out
    assert "Risk: CRITICAL" in captured.out
    assert "Test Desc" in captured.out

    # Test fallback risk
    item2 = {"id": "2", "title": "Test Title 2"}
    display.print_item(2, item2)
    captured2 = capsys.readouterr()
    assert "Risk: MEDIUM" in captured2.out

def test_display_print_summary(capsys):
    display.print_summary(10, 2, 1, 80.5)
    captured = capsys.readouterr()
    assert "Audit Summary" in captured.out
    assert "Passed : 10" in captured.out
    assert "Failed : 2" in captured.out
    assert "Skipped: 1" in captured.out
    assert "Score  : 80.5%" in captured.out
