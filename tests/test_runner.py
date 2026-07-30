import json
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "b_framework.json").touch()
    (tmp_path / "a_framework.json").touch()
    (tmp_path / "c_framework.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert frameworks == ["a_framework", "b_framework"]

def test_load_checklist_success(tmp_path):
    mock_data = {"framework": "Test", "items": []}
    framework_file = tmp_path / "test_fw.json"
    with open(framework_file, "w") as f:
        json.dump(mock_data, f)

    data = load_checklist(tmp_path, "test_fw")
    assert data == mock_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(tmp_path, "missing")
