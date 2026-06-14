import pytest
from pathlib import Path
import json

from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary, console
from core.exporter import export_json, export_csv, export_html


def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks dir
    (tmp_path / "owasp.json").touch()
    (tmp_path / "nist.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"owasp", "nist"}


def test_load_checklist_success(tmp_path):
    # Setup mock checklist file
    checklist_path = tmp_path / "owasp.json"
    data = {"framework": "OWASP", "items": [{"id": "A01"}]}
    with open(checklist_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "owasp")
    assert loaded_data == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(tmp_path, "missing")

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output


def test_print_item_default_risk():
    item = {"id": "1", "title": "Test Item", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] 1 - Test Item" in output
    assert "Risk: MEDIUM" in output
    assert "Desc" in output


def test_print_item_custom_risk():
    item = {"id": "2", "title": "Critical Item", "risk": "CRITICAL"}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "[2] 2 - Critical Item" in output
    assert "Risk: CRITICAL" in output


def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 80.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 80.5%" in output

def test_export_json(tmp_path):
    output = tmp_path / "report.json"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_json(results, "OWASP", 100.0, str(output))

    assert output.exists()
    data = json.loads(output.read_text())
    assert data["framework"] == "OWASP"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data


def test_export_csv(tmp_path):
    output = tmp_path / "report.csv"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": "good"}]
    export_csv(results, str(output))

    assert output.exists()
    content = output.read_text()
    assert "id,title,risk,status,notes" in content
    assert "1,Test,LOW,PASS,good" in content


def test_export_html(tmp_path):
    output = tmp_path / "report.html"
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": "bad"},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "NIST", 33.3, 1, 1, 1, str(output))

    assert output.exists()
    content = output.read_text()
    assert "NIST" in content
    assert "Score: <strong>33.3%</strong>" in content
    assert "P:1 F:1 S:1" in content
    assert "<td>T1</td>" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content
