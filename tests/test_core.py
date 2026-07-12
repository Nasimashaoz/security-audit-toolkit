import json
import csv
from pathlib import Path
import pytest
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary, console


def test_get_available_frameworks(tmp_path):
    (tmp_path / "test_fw.json").touch()
    (tmp_path / "test_fw2.json").touch()
    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test_fw", "test_fw2"}


def test_load_checklist(tmp_path):
    fw_path = tmp_path / "my_framework.json"
    data = {"framework": "My Framework", "items": [{"id": "1"}]}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "my_framework")
    assert loaded_data == data

    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")


def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_json(results, "Test Framework", 100.0, str(out_file))

    with open(out_file) as f:
        data = json.load(f)
        assert data["framework"] == "Test Framework"
        assert data["score"] == 100.0
        assert data["results"] == results
        assert "timestamp" in data


def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": "n"}]
    export_csv(results, str(out_file))

    with open(out_file, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0] == results[0]


def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "Test HTML", 33.3, 1, 1, 1, str(out_file))

    with open(out_file) as f:
        content = f.read()
        assert "Test HTML" in content
        assert "33.3%" in content
        assert "<td>T1</td>" in content
        assert "color:green" in content
        assert "color:red" in content
        assert "color:gray" in content


def test_display_helpers():
    with console.capture() as capture:
        print_header("1.0")
        item = {"id": "A1", "title": "Title1", "risk": "HIGH", "description": "Desc"}
        print_item(1, item)
        print_summary(10, 2, 1, 85.5)

    output = capture.get()
    assert "Security Audit Toolkit v1.0" in output
    assert "[1] A1 - Title1" in output
    assert "Risk: HIGH" in output
    assert "Desc" in output
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 85.5%" in output

    with console.capture() as capture2:
        item2 = {"id": "A2", "title": "Title2"}
        print_item(2, item2)

    output2 = capture2.get()
    assert "[2] A2 - Title2" in output2
    assert "Risk: MEDIUM" in output2
