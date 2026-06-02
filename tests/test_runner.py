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
    framework_data = {"framework": "TEST", "items": [{"id": "T1"}]}
    test_file = tmp_path / "test_fw.json"
    with open(test_file, "w") as f:
        json.dump(framework_data, f)

    data = load_checklist(tmp_path, "test_fw")
    assert data["framework"] == "TEST"

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")
