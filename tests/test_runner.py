import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    # Create some mock frameworks
    (frameworks_dir / "test1.json").touch()
    (frameworks_dir / "test2.json").touch()
    (frameworks_dir / "not_json.txt").touch()

    frameworks = get_available_frameworks(frameworks_dir)
    assert sorted(frameworks) == ["test1", "test2"]

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    mock_data = {"framework": "TEST", "items": []}
    with open(frameworks_dir / "testfw.json", "w") as f:
        json.dump(mock_data, f)

    data = load_checklist(frameworks_dir, "testfw")
    assert data == mock_data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError) as exc_info:
        load_checklist(frameworks_dir, "missingfw")

    assert "not found" in str(exc_info.value)
    assert "missingfw" in str(exc_info.value)
