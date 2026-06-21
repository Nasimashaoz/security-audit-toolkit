import json
import pytest
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_fw.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "test_fw.json"
    data = {"framework": "Test Framework", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "test_fw")
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing_fw")
