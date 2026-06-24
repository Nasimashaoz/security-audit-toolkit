import pytest
from pathlib import Path
import json
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Create some dummy framework files
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    data = {"framework": "TEST", "items": [{"id": "T1"}]}
    fw_file = tmp_path / "test.json"
    with open(fw_file, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(tmp_path, "test")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")
