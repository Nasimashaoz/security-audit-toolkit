import json
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test_fw.json").touch()
    (tmp_path / "another_fw.json").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test_fw", "another_fw"}

def test_load_checklist_success(tmp_path):
    data = {"framework": "test", "items": []}
    file_path = tmp_path / "test_fw.json"
    with open(file_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "test_fw")
    assert loaded_data == data

def test_load_checklist_missing(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing_fw' not found"):
        load_checklist(tmp_path, "missing_fw")
