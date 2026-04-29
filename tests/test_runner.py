import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "notjson.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_get_available_frameworks_empty(tmp_path):
    frameworks = get_available_frameworks(tmp_path)
    assert frameworks == []

def test_load_checklist_success(tmp_path):
    file_path = tmp_path / "dummy.json"
    data = {"framework": "dummy", "items": [{"id": "1"}]}
    with open(file_path, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(tmp_path, "dummy")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")
