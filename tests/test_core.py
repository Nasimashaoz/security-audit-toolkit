import json
from pathlib import Path
import pytest
from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary, RISK_COLORS
from core.exporter import export_json, export_csv, export_html


def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()
    frameworks = get_available_frameworks(tmp_path)
    assert sorted(frameworks) == ["fw1", "fw2"]


def test_load_checklist_success(tmp_path):
    data = {"framework": "test", "items": []}
    fw_file = tmp_path / "test.json"
    with open(fw_file, "w") as f:
        json.dump(data, f)
    result = load_checklist(tmp_path, "test")
    assert result == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")


def test_print_header(capsys):
    print_header("1.0.0")
    # rich writes directly to stdout/stderr depending on the console setup.
    # We mainly just want to verify it runs without crashing,
    # but we can try to capture using capsys if necessary.
    # Rich uses its own stdout capture, we'll just check it doesn't crash.


def test_print_item():
    item_medium = {"id": "1", "title": "Test 1"} # Default medium
    item_high = {"id": "2", "title": "Test 2", "risk": "HIGH", "description": "desc"}
    print_item(1, item_medium)
    print_item(2, item_high)
    # Testing for exceptions


def test_print_summary():
    print_summary(10, 2, 1, 80.5)


def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_json(results, "TEST_FW", 100.0, str(out_file))
    assert out_file.exists()
    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "TEST_FW"
    assert data["score"] == 100.0
    assert data["results"] == results
    assert "timestamp" in data


def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "1", "title": "T", "risk": "LOW", "status": "PASS", "notes": ""}]
    export_csv(results, str(out_file))
    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()
    assert "1,T,LOW,PASS" in content
    assert "id,title,risk,status,notes" in content


def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "1", "title": "T1", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "2", "title": "T2", "risk": "HIGH", "status": "FAIL", "notes": ""},
        {"id": "3", "title": "T3", "risk": "MEDIUM", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "TEST_FW", 50.0, 1, 1, 1, str(out_file))
    assert out_file.exists()
    with open(out_file) as f:
        content = f.read()
    assert "TEST_FW" in content
    assert "Score: <strong>50.0%</strong>" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content
