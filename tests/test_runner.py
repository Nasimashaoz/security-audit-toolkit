import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    # Create dummy json files
    (frameworks_dir / "test1.json").touch()
    (frameworks_dir / "test2.json").touch()
    (frameworks_dir / "not_a_framework.txt").touch()

    frameworks = get_available_frameworks(frameworks_dir)
    assert set(frameworks) == {"test1", "test2"}
    assert len(frameworks) == 2

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    test_data = {"framework": "test_fw", "items": [{"id": "1", "title": "Test"}]}

    test_file = frameworks_dir / "test_fw.json"
    with open(test_file, "w") as f:
        json.dump(test_data, f)

    loaded_data = load_checklist(frameworks_dir, "test_fw")
    assert loaded_data == test_data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError) as exc_info:
        load_checklist(frameworks_dir, "missing_fw")

    assert "missing_fw" in str(exc_info.value)
