import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Create mock frameworks
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist(tmp_path):
    # Test valid checklist
    test_file = tmp_path / "valid.json"
    test_data = {"framework": "test", "items": []}
    with open(test_file, "w") as f:
        json.dump(test_data, f)

    loaded = load_checklist(tmp_path, "valid")
    assert loaded == test_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing")
