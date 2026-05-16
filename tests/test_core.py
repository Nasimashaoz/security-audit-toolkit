import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary

@pytest.fixture
def mock_frameworks_dir(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    # Create mock JSON
    data = {"framework": "test_fw", "version": "1.0", "items": [{"id": "1", "title": "test"}]}
    with open(frameworks_dir / "test1.json", "w") as f:
        json.dump(data, f)

    return frameworks_dir

def test_get_available_frameworks(mock_frameworks_dir):
    frameworks = get_available_frameworks(mock_frameworks_dir)
    assert frameworks == ["test1"]

def test_load_checklist_success(mock_frameworks_dir):
    data = load_checklist(mock_frameworks_dir, "test1")
    assert data["framework"] == "test_fw"

def test_load_checklist_not_found(mock_frameworks_dir):
    with pytest.raises(FileNotFoundError):
        load_checklist(mock_frameworks_dir, "missing")

def test_print_header(capsys):
    print_header("1.0.0")
    # Just checking it doesn't crash, rich output is hard to assert exactly due to formatting
    captured = capsys.readouterr()
    # It prints to console via rich, which may not be fully captured by capsys if it uses a custom sys.stdout.
    # but we can at least ensure it executes without error.

def test_print_item():
    item = {"id": "1", "title": "Title", "risk": "CRITICAL", "description": "Desc"}
    print_item(1, item)

def test_print_item_default_risk():
    item = {"id": "1", "title": "Title"}
    print_item(1, item)

def test_print_summary():
    print_summary(1, 1, 1, 50.0)

def test_export_json(tmp_path):
    output = tmp_path / "out.json"
    results = [{"id": "1"}]
    export_json(results, "FW", 100.0, str(output))
    assert output.exists()
    data = json.loads(output.read_text())
    assert data["framework"] == "FW"
    assert data["score"] == 100.0

def test_export_csv(tmp_path):
    output = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T", "risk": "L", "status": "P", "notes": ""}]
    export_csv(results, str(output))
    assert output.exists()

def test_export_html(tmp_path):
    output = tmp_path / "out.html"
    results = [{"id": "1", "title": "T", "risk": "L", "status": "PASS", "notes": ""},
               {"id": "2", "title": "T", "risk": "L", "status": "FAIL", "notes": ""},
               {"id": "3", "title": "T", "risk": "L", "status": "SKIP", "notes": ""}]
    export_html(results, "FW", 100.0, 1, 0, 0, str(output))
    assert output.exists()
    text = output.read_text()
    assert "Audit Report" in text
