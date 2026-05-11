import pytest
import json
from pathlib import Path
from unittest.mock import patch, MagicMock
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary

@pytest.fixture
def temp_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    # Create mock framework files
    owasp_data = {"framework": "OWASP", "version": "1.0", "items": [{"id": "A1", "title": "Test"}]}
    nist_data = {"framework": "NIST"}

    (frameworks_dir / "owasp.json").write_text(json.dumps(owasp_data))
    (frameworks_dir / "nist.json").write_text(json.dumps(nist_data))

    return frameworks_dir

def test_get_available_frameworks(temp_frameworks):
    frameworks = get_available_frameworks(temp_frameworks)
    assert set(frameworks) == {"owasp", "nist"}

def test_load_checklist_success(temp_frameworks):
    data = load_checklist(temp_frameworks, "owasp")
    assert data["framework"] == "OWASP"
    assert len(data["items"]) == 1

def test_load_checklist_not_found(temp_frameworks):
    with pytest.raises(FileNotFoundError):
        load_checklist(temp_frameworks, "missing")

@patch("core.display.console")
def test_print_header(mock_console):
    print_header("1.2.3")
    mock_console.print.assert_called_once()
    args = mock_console.print.call_args[0]
    assert "Security Audit Toolkit v1.2.3" in str(args[0].renderable)

@patch("core.display.console")
def test_print_item(mock_console):
    item = {"id": "A1", "title": "Test Control", "risk": "CRITICAL", "description": "Desc"}
    print_item(1, item)
    assert mock_console.print.call_count == 3
    assert "A1 - Test Control" in mock_console.print.call_args_list[0][0][0]
    assert "red" in mock_console.print.call_args_list[1][0][0] # Critical is red

@patch("core.display.console")
def test_print_item_default_risk(mock_console):
    item = {"id": "A2", "title": "Another Control"}
    print_item(2, item)
    assert mock_console.print.call_count == 3
    assert "yellow" in mock_console.print.call_args_list[1][0][0] # Default is MEDIUM (yellow)

@patch("core.display.console")
def test_print_summary(mock_console):
    print_summary(5, 2, 1, 62.5)
    assert mock_console.print.call_count == 5
    assert "Passed :" in mock_console.print.call_args_list[1][0][0]
    assert "62.5%" in mock_console.print.call_args_list[4][0][0]

@pytest.fixture
def sample_results():
    return [
        {"id": "A1", "title": "Access Control", "risk": "HIGH", "status": "FAIL", "notes": "No MFA"},
        {"id": "A2", "title": "Crypto", "risk": "MEDIUM", "status": "PASS", "notes": ""}
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "report.json"
    export_json(sample_results, "OWASP", 50.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "OWASP"
    assert data["score"] == 50.0
    assert len(data["results"]) == 2
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    import csv
    out_file = tmp_path / "report.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["id"] == "A1"
        assert rows[0]["status"] == "FAIL"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "report.html"
    export_html(sample_results, "OWASP", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "<title>Audit Report</title>" in content
    assert "<h2>OWASP</h2>" in content
    assert "<td>A1</td>" in content
    assert "color:red'>FAIL</td>" in content
    assert "color:green'>PASS</td>" in content
