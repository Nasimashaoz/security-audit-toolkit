import pytest
import json
import csv
from core import exporter


@pytest.fixture
def mock_results():
    return [
        {"id": "C1", "title": "Control 1", "risk": "HIGH", "status": "FAIL", "notes": "Missing config"},
        {"id": "C2", "title": "Control 2", "risk": "LOW", "status": "PASS", "notes": ""},
        {"id": "C3", "title": "Control 3", "risk": "MEDIUM", "status": "SKIP", "notes": "N/A"}
    ]


def test_export_json(tmp_path, mock_results):
    out_file = tmp_path / "test_report.json"
    exporter.export_json(mock_results, "Test Framework", 33.3, str(out_file))

    assert out_file.exists()
    data = json.loads(out_file.read_text())

    assert data["framework"] == "Test Framework"
    assert data["score"] == 33.3
    assert len(data["results"]) == 3
    assert data["results"][0]["id"] == "C1"
    assert "timestamp" in data


def test_export_csv(tmp_path, mock_results):
    out_file = tmp_path / "test_report.csv"
    exporter.export_csv(mock_results, str(out_file))

    assert out_file.exists()

    with open(out_file, newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) == 3
    assert rows[0]["id"] == "C1"
    assert rows[0]["title"] == "Control 1"
    assert rows[0]["risk"] == "HIGH"
    assert rows[0]["status"] == "FAIL"
    assert rows[0]["notes"] == "Missing config"


def test_export_html(tmp_path, mock_results):
    out_file = tmp_path / "test_report.html"
    exporter.export_html(mock_results, "Test Framework", 33.3, passed=1, failed=1, skipped=1, output=str(out_file))

    assert out_file.exists()
    content = out_file.read_text()

    # Check basic HTML structure and content
    assert "<title>Audit Report</title>" in content
    assert "Test Framework" in content
    assert "Score: <strong>33.3%</strong>" in content
    assert "P:1 F:1 S:1" in content

    # Check table rows and colors
    assert "<td>C1</td><td>Control 1</td><td>HIGH</td><td style='color:red'>FAIL</td><td>Missing config</td>" in content
    assert "<td>C2</td><td>Control 2</td><td>LOW</td><td style='color:green'>PASS</td><td></td>" in content
    assert "<td>C3</td><td>Control 3</td><td>MEDIUM</td><td style='color:gray'>SKIP</td><td>N/A</td>" in content
