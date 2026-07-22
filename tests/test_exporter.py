import json
import csv
import pytest
from core.exporter import export_json, export_csv, export_html


@pytest.fixture
def sample_results():
    return [
        {"id": "A1", "title": "Test 1", "risk": "HIGH", "status": "FAIL", "notes": "Fails"},
        {"id": "A2", "title": "Test 2", "risk": "LOW", "status": "PASS", "notes": "Ok"},
        {"id": "A3", "title": "Test 3", "risk": "MEDIUM", "status": "SKIP", "notes": "Skipped"},
    ]


def test_export_json(tmp_path, sample_results):
    out_file = tmp_path / "out.json"
    export_json(sample_results, "TEST_FW", 50.0, str(out_file))

    with open(out_file) as f:
        data = json.load(f)

    assert data["framework"] == "TEST_FW"
    assert data["score"] == 50.0
    assert "timestamp" in data
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "A1"


def test_export_csv(tmp_path, sample_results):
    out_file = tmp_path / "out.csv"
    export_csv(sample_results, str(out_file))

    with open(out_file, newline='') as f:
        reader = list(csv.DictReader(f))

    assert len(reader) == 3
    assert reader[0]["id"] == "A1"
    assert reader[0]["status"] == "FAIL"


def test_export_html(tmp_path, sample_results):
    out_file = tmp_path / "out.html"
    export_html(sample_results, "TEST_FW", 50.0, 1, 1, 1, str(out_file))

    with open(out_file) as f:
        content = f.read()

    assert "TEST_FW" in content
    assert "50.0%" in content
    assert "P:1 F:1 S:1" in content
    assert "A1" in content
    assert "Test 1" in content
    assert "color:red" in content
    assert "color:green" in content
    assert "color:gray" in content
