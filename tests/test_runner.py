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

def test_load_checklist(tmp_path):
    test_file = tmp_path / "myframework.json"
    data = {"framework": "MyFramework", "version": "1.0"}
    with open(test_file, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "myframework")
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(tmp_path, "missing")
