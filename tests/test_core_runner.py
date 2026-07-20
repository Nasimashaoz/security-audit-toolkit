import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "test_fw.json"
    fw_data = {"framework": "Test FW", "items": []}
    fw_path.write_text(json.dumps(fw_data))

    loaded_data = load_checklist(tmp_path, "test_fw")
    assert loaded_data == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as exc_info:
        load_checklist(tmp_path, "nonexistent")
    assert "not found" in str(exc_info.value)
