import json
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    # Create some mock framework JSON files
    (frameworks_dir / "test_fw1.json").touch()
    (frameworks_dir / "test_fw2.json").touch()
    (frameworks_dir / "not_json.txt").touch()

    frameworks = get_available_frameworks(frameworks_dir)
    assert set(frameworks) == {"test_fw1", "test_fw2"}

def test_get_available_frameworks_empty(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    frameworks = get_available_frameworks(frameworks_dir)
    assert frameworks == []

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    mock_data = {"framework": "TEST", "items": [{"id": "T1", "title": "Test Item"}]}
    with open(frameworks_dir / "test.json", "w") as f:
        json.dump(mock_data, f)

    data = load_checklist(frameworks_dir, "test")
    assert data == mock_data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found at"):
        load_checklist(frameworks_dir, "missing")
