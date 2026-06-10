from pathlib import Path
import json
import csv
import pytest
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test.json").touch()
    assert "test" in get_available_frameworks(tmp_path)

def test_load_checklist(tmp_path):
    data = {"framework": "Test"}
    path = tmp_path / "test.json"
    path.write_text(json.dumps(data))
    assert load_checklist(tmp_path, "test") == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "not_found")

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    export_json([{"id": "A1"}], "OWASP", 100.0, str(out_file))
    assert "OWASP" in out_file.read_text()

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    export_csv([{"id": "A1", "title": "T", "risk": "R", "status": "S", "notes": "N"}], str(out_file))
    assert "A1,T,R,S,N" in out_file.read_text()

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    export_html([{"id": "A1", "title": "T", "risk": "R", "status": "PASS", "notes": "N"}], "OWASP", 100.0, 1, 0, 0, str(out_file))
    assert "OWASP" in out_file.read_text()

def test_display(capsys):
    print_header("1.0.0")
    print_item(1, {"id": "A1", "title": "T", "risk": "CRITICAL", "description": "D"})
    print_summary(1, 0, 0, 100.0)
    # Testing display purely for coverage
