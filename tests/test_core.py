import os
import json
import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch

from core import display, exporter, runner

def test_display_print_header(capsys):
    display.print_header("1.0.0")
    captured = capsys.readouterr()
    assert "Security Audit Toolkit v1.0.0" in captured.out

def test_display_print_item(capsys):
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Desc here"
    }
    display.print_item(1, item)
    captured = capsys.readouterr()
    assert "A01" in captured.out
    assert "Broken Access Control" in captured.out
    assert "CRITICAL" in captured.out

def test_display_print_item_no_risk(capsys):
    item = {
        "id": "T01",
        "title": "Test without risk",
    }
    display.print_item(1, item)
    captured = capsys.readouterr()
    assert "T01" in captured.out
    assert "MEDIUM" in captured.out

def test_display_print_summary(capsys):
    display.print_summary(10, 2, 3, 85.5)
    captured = capsys.readouterr()
    assert "Audit Summary" in captured.out
    assert "Passed" in captured.out
    assert "10" in captured.out
    assert "Failed" in captured.out
    assert "2" in captured.out
    assert "Skipped" in captured.out
    assert "3" in captured.out
    assert "85.5%" in captured.out

def test_exporter_export_json():
    results = [{"id": "1", "title": "A", "risk": "LOW", "status": "PASS", "notes": ""}]
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        out_file = tf.name
    try:
        exporter.export_json(results, "TEST_FW", 100.0, out_file)
        with open(out_file, "r") as f:
            data = json.load(f)
            assert data["framework"] == "TEST_FW"
            assert data["score"] == 100.0
            assert len(data["results"]) == 1
    finally:
        os.remove(out_file)

def test_exporter_export_csv():
    results = [{"id": "1", "title": "A", "risk": "LOW", "status": "PASS", "notes": ""}]
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
        out_file = tf.name
    try:
        exporter.export_csv(results, out_file)
        with open(out_file, "r") as f:
            content = f.read()
            assert "1,A,LOW,PASS" in content
    finally:
        os.remove(out_file)

def test_exporter_export_html():
    results = [
        {"id": "1", "title": "A", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "B", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "C", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as tf:
        out_file = tf.name
    try:
        exporter.export_html(results, "TEST_FW", 33.3, 1, 1, 1, out_file)
        with open(out_file, "r") as f:
            content = f.read()
            assert "TEST_FW" in content
            assert "33.3%" in content
            assert "<td>1</td><td>A</td>" in content
            assert "green'>PASS" in content
            assert "red'>FAIL" in content
            assert "gray'>SKIP" in content
    finally:
        os.remove(out_file)

def test_runner_get_available_frameworks():
    # Use real directory
    frameworks_dir = Path(__file__).parent.parent / "frameworks"
    frameworks = runner.get_available_frameworks(frameworks_dir)
    assert "owasp" in frameworks
    assert "nist" in frameworks
    assert "iso27001" in frameworks

def test_runner_load_checklist():
    frameworks_dir = Path(__file__).parent.parent / "frameworks"
    data = runner.load_checklist(frameworks_dir, "owasp")
    assert "framework" in data
    assert "items" in data
    assert len(data["items"]) == 10

def test_runner_load_checklist_not_found():
    frameworks_dir = Path(__file__).parent.parent / "frameworks"
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(frameworks_dir, "nonexistent")

def test_framework_content_validity():
    frameworks_dir = Path(__file__).parent.parent / "frameworks"
    frameworks = runner.get_available_frameworks(frameworks_dir)

    for fw in frameworks:
        data = runner.load_checklist(frameworks_dir, fw)
        assert "framework" in data
        assert "version" in data
        assert "items" in data
        assert isinstance(data["items"], list)

        for item in data["items"]:
            assert "id" in item
            assert "title" in item
