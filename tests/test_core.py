import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
from core.display import print_header, print_item, print_summary
from core.exporter import export_json, export_csv, export_html

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist(tmp_path):
    test_file = tmp_path / "my_fw.json"
    with open(test_file, "w") as f:
        json.dump({"framework": "MY_FW"}, f)

    data = load_checklist(tmp_path, "my_fw")
    assert data["framework"] == "MY_FW"

    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "does_not_exist")

def test_print_header(capsys):
    print_header("1.2.3")
    captured = capsys.readouterr()
    assert "Security Audit Toolkit" in captured.out
    assert "1.2.3" in captured.out

def test_print_item(capsys):
    item = {"id": "A1", "title": "Test Item", "risk": "HIGH", "description": "Desc"}
    print_item(1, item)
    captured = capsys.readouterr()
    assert "[1] A1 - Test Item" in captured.out
    assert "Risk: HIGH" in captured.out
    assert "Desc" in captured.out

    # Test fallback risk
    item_no_risk = {"id": "A2", "title": "No Risk"}
    print_item(2, item_no_risk)
    captured2 = capsys.readouterr()
    assert "Risk: MEDIUM" in captured2.out

def test_print_summary(capsys):
    print_summary(5, 2, 1, 62.5)
    captured = capsys.readouterr()
    assert "Audit Summary" in captured.out
    assert "Passed :" in captured.out
    assert "5" in captured.out
    assert "Failed :" in captured.out
    assert "2" in captured.out
    assert "Skipped:" in captured.out
    assert "1" in captured.out
    assert "Score  : 62.5%" in captured.out

def test_export_json(tmp_path):
    out_file = tmp_path / "out.json"
    results = [{"id": "A1", "status": "PASS"}]
    export_json(results, "FW_NAME", 100.0, str(out_file))

    with open(out_file) as f:
        data = json.load(f)
    assert data["framework"] == "FW_NAME"
    assert data["score"] == 100.0
    assert len(data["results"]) == 1
    assert "timestamp" in data

def test_export_csv(tmp_path):
    out_file = tmp_path / "out.csv"
    results = [{"id": "A1", "title": "Title", "risk": "HIGH", "status": "PASS", "notes": ""}]
    export_csv(results, str(out_file))

    with open(out_file) as f:
        content = f.read()
    assert "id,title,risk,status,notes" in content
    assert "A1,Title,HIGH,PASS," in content

def test_export_html(tmp_path):
    out_file = tmp_path / "out.html"
    results = [
        {"id": "A1", "title": "Title1", "risk": "HIGH", "status": "PASS", "notes": ""},
        {"id": "A2", "title": "Title2", "risk": "CRITICAL", "status": "FAIL", "notes": "Oops"},
        {"id": "A3", "title": "Title3", "risk": "LOW", "status": "SKIP", "notes": ""}
    ]
    export_html(results, "FW_NAME", 33.3, 1, 1, 1, str(out_file))

    with open(out_file) as f:
        content = f.read()
    assert "<title>Audit Report</title>" in content
    assert "<h2>FW_NAME</h2>" in content
    assert "Score: <strong>33.3%</strong> | P:1 F:1 S:1" in content
    assert "<td>A1</td>" in content
    assert "color:green'>PASS" in content
    assert "color:red'>FAIL" in content
    assert "color:gray'>SKIP" in content
