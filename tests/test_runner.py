import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    data = {"framework": "TestFramework", "items": []}
    file_path = tmp_path / "test_framework.json"
    with open(file_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "test_framework")
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as excinfo:
        load_checklist(tmp_path, "missing_framework")
    assert "not found" in str(excinfo.value)
