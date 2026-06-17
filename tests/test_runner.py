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
    fw_name = "myfw"
    fw_path = tmp_path / f"{fw_name}.json"
    data = {"framework": "My Framework", "items": []}
    fw_path.write_text(json.dumps(data))

    loaded_data = load_checklist(tmp_path, fw_name)
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missingfw")
