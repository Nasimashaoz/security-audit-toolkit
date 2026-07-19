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
    fw_path = tmp_path / "myfw.json"
    fw_data = {"framework": "MYFW", "items": []}
    fw_path.write_text(json.dumps(fw_data))

    loaded = load_checklist(tmp_path, "myfw")
    assert loaded == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as exc_info:
        load_checklist(tmp_path, "missing_fw")
    assert "Framework 'missing_fw' not found" in str(exc_info.value)
