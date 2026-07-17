import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
import json

def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks dir
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    (frameworks_dir / "test1.json").touch()
    (frameworks_dir / "test2.json").touch()

    frameworks = get_available_frameworks(frameworks_dir)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    test_file = frameworks_dir / "valid.json"
    data = {"framework": "VALID", "items": []}
    with open(test_file, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(frameworks_dir, "valid")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError):
        load_checklist(frameworks_dir, "missing")
