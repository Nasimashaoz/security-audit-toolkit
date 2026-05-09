import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
import json

def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    # Setup mock checklist
    data = {"framework": "TEST", "items": []}
    file_path = tmp_path / "test.json"
    with open(file_path, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(tmp_path, "test")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing")
