import pytest
import os
import json
import csv
from pathlib import Path
from core import runner, exporter

def test_get_available_frameworks():
    fw_dir = Path("frameworks")
    frameworks = runner.get_available_frameworks(fw_dir)
    assert 'owasp' in frameworks
    assert 'nist' in frameworks
    assert 'iso27001' in frameworks

def test_load_checklist_success():
    fw_dir = Path("frameworks")
    data = runner.load_checklist(fw_dir, 'owasp')
    assert data['framework'] == 'OWASP Top 10'
    assert 'items' in data
    assert len(data['items']) == 10

def test_load_checklist_failure():
    fw_dir = Path("frameworks")
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(fw_dir, 'doesnotexist')

def test_export_json(tmp_path):
    output_file = tmp_path / "output.json"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    exporter.export_json(results, "Test Framework", 100.0, str(output_file))

    with open(output_file, 'r') as f:
        data = json.load(f)
        assert data['framework'] == "Test Framework"
        assert data['score'] == 100.0
        assert len(data['results']) == 1
        assert data['results'][0]['id'] == "1"

def test_export_csv(tmp_path):
    output_file = tmp_path / "output.csv"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    exporter.export_csv(results, str(output_file))

    with open(output_file, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]['id'] == "1"
        assert rows[0]['title'] == "Test"

def test_export_html(tmp_path):
    output_file = tmp_path / "output.html"
    results = [{"id": "1", "title": "Test", "risk": "LOW", "status": "PASS", "notes": ""}]
    exporter.export_html(results, "Test Framework", 100.0, 1, 0, 0, str(output_file))

    with open(output_file, 'r') as f:
        html = f.read()
        assert "Test Framework" in html
        assert "100.0%" in html
        assert "<td>1</td>" in html
        assert "<td>Test</td>" in html
