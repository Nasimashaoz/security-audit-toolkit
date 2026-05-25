import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Create mock frameworks
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_framework.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "myfw.json"
    data = {"framework": "My FW", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(tmp_path, "myfw")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing_fw")
