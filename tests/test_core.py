import json
import csv
import pytest
from pathlib import Path

from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary

@pytest.fixture
def temp_frameworks_dir(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    mock_data = {
        "framework": "MOCK",
        "version": "1.0",
        "items": [
            {"id": "M1", "title": "Mock 1", "risk": "HIGH"}
        ]
    }
    with open(frameworks_dir / "mock.json", "w") as f:
        json.dump(mock_data, f)

    return frameworks_dir

def test_get_available_frameworks(temp_frameworks_dir):
    frameworks = get_available_frameworks(temp_frameworks_dir)
    assert frameworks == ["mock"]

def test_load_checklist_success(temp_frameworks_dir):
    data = load_checklist(temp_frameworks_dir, "mock")
    assert data["framework"] == "MOCK"
    assert len(data["items"]) == 1

def test_load_checklist_not_found(temp_frameworks_dir):
    with pytest.raises(FileNotFoundError):
        load_checklist(temp_frameworks_dir, "missing")

def test_print_header(capsys):
    print_header("1.0.0")
    # Can't easily test rich console output with capsys but making sure it doesn't crash

def test_print_item(capsys):
    print_item(1, {"id": "ID", "title": "TITLE", "risk": "CRITICAL", "description": "DESC"})
    print_item(2, {"id": "ID2", "title": "TITLE2"}) # default risk

def test_print_summary(capsys):
    print_summary(10, 5, 2, 85.0)

@pytest.fixture
def mock_results():
    return [
        {"id": "1", "title": "Item 1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "Item 2", "risk": "LOW", "status": "FAIL", "notes": "Failed it"}
    ]

def test_export_json(tmp_path, mock_results):
    output_file = tmp_path / "out.json"
    export_json(mock_results, "MOCK_FW", 50.0, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        data = json.load(f)
        assert data["framework"] == "MOCK_FW"
        assert data["score"] == 50.0
        assert len(data["results"]) == 2
        assert "timestamp" in data

def test_export_csv(tmp_path, mock_results):
    output_file = tmp_path / "out.csv"
    export_csv(mock_results, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["id"] == "1"
        assert rows[1]["status"] == "FAIL"

def test_export_html(tmp_path, mock_results):
    output_file = tmp_path / "out.html"
    export_html(mock_results, "MOCK_FW", 50.0, 1, 1, 0, str(output_file))

    assert output_file.exists()
    with open(output_file) as f:
        content = f.read()
        assert "Audit Report" in content
        assert "MOCK_FW" in content
        assert "50.0%" in content
        assert "Item 1" in content
        assert "Item 2" in content
