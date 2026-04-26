import pytest
import os
import json
import csv
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html

def test_get_available_frameworks(tmp_path):
    # Create mock frameworks dir
    (tmp_path / "mock1.json").touch()
    (tmp_path / "mock2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert sorted(frameworks) == ["mock1", "mock2"]

def test_load_checklist(tmp_path):
    fw_path = tmp_path / "testfw.json"
    data = {"framework": "test", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "testfw")
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")

def test_export_json(tmp_path):
    output = tmp_path / "out.json"
    results = [{"id": "1", "status": "PASS"}]
    export_json(results, "Test FW", 100.0, str(output))

    assert output.exists()
    with open(output) as f:
        data = json.load(f)
        assert data["framework"] == "Test FW"
        assert data["score"] == 100.0
        assert data["results"] == results
        assert "timestamp" in data

def test_export_csv(tmp_path):
    output = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_csv(results, str(output))

    assert output.exists()
    with open(output, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["id"] == "1"

def test_export_html(tmp_path):
    output = tmp_path / "out.html"
    results = [{"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_html(results, "Test FW", 100.0, 1, 0, 0, str(output))

    assert output.exists()
    with open(output) as f:
        content = f.read()
        assert "Test FW" in content
        assert "100.0%" in content
        assert "PASS" in content
