import pytest
from pathlib import Path
import json
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    # Setup mock framework file
    fw_path = tmp_path / "test_fw.json"
    fw_data = {"framework": "Test FW", "items": []}
    fw_path.write_text(json.dumps(fw_data))

    data = load_checklist(tmp_path, "test_fw")
    assert data == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found at"):
        load_checklist(tmp_path, "missing")
