import json
import csv
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary, RISK_COLORS
from core.exporter import export_json, export_csv, export_html

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    (frameworks_dir / "owasp.json").touch()
    (frameworks_dir / "nist.json").touch()

    available = get_available_frameworks(frameworks_dir)
    assert set(available) == {"owasp", "nist"}

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    file_path = frameworks_dir / "test.json"
    data = {"framework": "Test", "items": []}
    with open(file_path, "w") as f:
        json.dump(data, f)

    result = load_checklist(frameworks_dir, "test")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    with pytest.raises(FileNotFoundError):
        load_checklist(frameworks_dir, "nonexistent")

def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_json(results, "Test Framework", 100.0, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        data = json.load(f)
        assert data["framework"] == "Test Framework"
        assert data["score"] == 100.0
        assert data["results"] == results
        assert "timestamp" in data

def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_csv(results, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0] == results[0]

def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    results = [
        {"id": "1", "title": "Test Pass", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Test Fail", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "Test Skip", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "Test Framework", 33.3, 1, 1, 1, str(output_file))

    assert output_file.exists()
    content = output_file.read_text()
    assert "Test Framework" in content
    assert "33.3%" in content
    assert "Test Pass" in content
    assert "green" in content
    assert "Test Fail" in content
    assert "red" in content
    assert "Test Skip" in content
    assert "gray" in content

def test_print_header(capsys):
    print_header("1.0.0")
    # Output to rich console is written to stdout usually, but we might just test it doesn't crash
    # To properly test rich we can capture stdout or use rich.console.Console with file redirect.
    # However just calling it for coverage is fine for basic display logic unless it crashes.
    pass

def test_print_item(capsys):
    item = {"id": "1", "title": "Test", "risk": "CRITICAL", "description": "Test Desc"}
    print_item(1, item)

    item_no_desc = {"id": "2", "title": "Test2"}
    print_item(2, item_no_desc)

def test_print_summary(capsys):
    print_summary(10, 2, 1, 85.0)
