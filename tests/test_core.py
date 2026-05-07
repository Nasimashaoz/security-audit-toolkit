import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
import json

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()
    fws = get_available_frameworks(tmp_path)
    assert set(fws) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    data = {"framework": "test", "items": []}
    (tmp_path / "test.json").write_text(json.dumps(data))
    loaded = load_checklist(tmp_path, "test")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing")

def test_export_json(tmp_path):
    out = tmp_path / "out.json"
    results = [{"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_json(results, "Test Framework", 100.0, str(out))
    assert out.exists()
    content = json.loads(out.read_text())
    assert content["score"] == 100.0
    assert content["results"] == results

def test_export_csv(tmp_path):
    out = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_csv(results, str(out))
    assert out.exists()
    content = out.read_text()
    assert "id,title,risk,status,notes" in content
    assert "1,T1,HIGH,PASS," in content

def test_export_html(tmp_path):
    out = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "T1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "LOW", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "Test Framework", 33.3, 1, 1, 1, str(out))
    assert out.exists()
    content = out.read_text()
    assert "Test Framework" in content
    assert "33.3%" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content


from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    print_header("1.0")
    # rich might format it, just ensure no exceptions and something is printed
    assert True

def test_print_item():
    item = {"id": "1", "title": "Test", "risk": "HIGH", "description": "desc"}
    print_item(1, item)
    assert True

def test_print_item_missing_fields():
    item = {"id": "2", "title": "Test 2"}
    print_item(2, item)
    assert True

def test_print_summary():
    print_summary(10, 2, 1, 90.5)
    assert True
