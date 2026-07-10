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
    framework = "my_fw"
    fw_file = tmp_path / f"{framework}.json"
    fw_data = {"framework": "my_fw", "items": []}

    with open(fw_file, "w") as f:
        json.dump(fw_data, f)

    loaded_data = load_checklist(tmp_path, framework)
    assert loaded_data == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing_fw' not found"):
        load_checklist(tmp_path, "missing_fw")
