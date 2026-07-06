import json
from pathlib import Path
import pytest
from datetime import datetime

from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary
from core.exporter import export_json, export_csv, export_html
from rich.console import Console


def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()
    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}


def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "testfw.json"
    data = {"framework": "testfw", "items": []}
    fw_path.write_text(json.dumps(data))

    loaded = load_checklist(tmp_path, "testfw")
    assert loaded == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missingfw")


def test_print_header(capsys):
    print_header("1.0.0")
    output = capsys.readouterr().out
    assert "Security Audit Toolkit v1.0.0" in output


def test_print_item(capsys):
    item = {"id": "A1", "title": "Test Title", "risk": "HIGH", "description": "Desc"}
    print_item(1, item)
    output = capsys.readouterr().out
    assert "[1] A1 - Test Title" in output
    assert "Risk: HIGH" in output
    assert "Desc" in output


def test_print_item_defaults(capsys):
    item = {"id": "A2", "title": "Test Title 2"}
    print_item(2, item)
    output = capsys.readouterr().out
    assert "[2] A2 - Test Title 2" in output
    assert "Risk: MEDIUM" in output


def test_print_summary(capsys):
    print_summary(10, 2, 3, 85.5)
    output = capsys.readouterr().out
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 3" in output
    assert "Score  : 85.5%" in output


def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "A1", "status": "PASS"}]
    export_json(results, "TEST_FW", 100.0, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["framework"] == "TEST_FW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data


def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "A1", "title": "Title", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_csv(results, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "id,title,risk,status,notes" in content
    assert "A1,Title,HIGH,PASS," in content


def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "A1", "title": "Title1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A2", "title": "Title2", "risk": "CRITICAL", "status": "FAIL", "notes": "Oops"},
        {"id": "A3", "title": "Title3", "risk": "LOW", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "TEST_FW", 50.0, 1, 1, 1, str(out_file))

    assert out_file.exists()
    content = out_file.read_text()
    assert "Audit Report" in content
    assert "TEST_FW" in content
    assert "Score: <strong>50.0%</strong> | P:1 F:1 S:1" in content
    assert "<td>A1</td>" in content
    assert "PASS</td>" in content
    assert "FAIL</td>" in content
    assert "SKIP</td>" in content
