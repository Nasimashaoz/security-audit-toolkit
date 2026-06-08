import pytest
from pathlib import Path
import json

from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "notjson.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    checklist_path = tmp_path / "testfw.json"
    data = {"framework": "TESTFW", "items": []}
    with open(checklist_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "testfw")
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")

from core.exporter import export_json, export_csv, export_html
import csv

@pytest.fixture
def sample_results():
    return [
        {"id": "A01", "title": "Broken Access Control", "risk": "CRITICAL", "status": "FAIL", "notes": "No check."},
        {"id": "A02", "title": "Cryptographic Failures", "risk": "HIGH", "status": "PASS", "notes": ""}
    ]

def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "test.json"
    export_json(sample_results, "OWASP", 50.0, str(out_file))

    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "OWASP"
    assert data["score"] == 50.0
    assert data["results"] == sample_results
    assert "timestamp" in data

def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "test.csv"
    export_csv(sample_results, str(out_file))

    assert out_file.exists()
    with open(out_file, newline="") as f:
        reader = list(csv.DictReader(f))
    assert len(reader) == 2
    assert reader[0]["id"] == "A01"
    assert reader[0]["status"] == "FAIL"

def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "test.html"
    export_html(sample_results, "OWASP", 50.0, 1, 1, 0, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "OWASP" in content
    assert "50.0%" in content
    assert "Broken Access Control" in content
    assert "FAIL" in content

from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {"id": "NIST-01", "title": "Access Control", "risk": "HIGH", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] NIST-01 - Access Control" in output
    assert "Risk:" in output
    assert "HIGH" in output
    assert "Desc" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 75.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "10" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "Score  : 75.5%" in output
