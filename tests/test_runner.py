import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_fw.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "test_fw.json"
    fw_data = {"framework": "Test FW", "items": []}
    fw_path.write_text(json.dumps(fw_data))

    result = load_checklist(tmp_path, "test_fw")
    assert result == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="not found"):
        load_checklist(tmp_path, "missing_fw")

def test_load_checklist_invalid_json(tmp_path):
    fw_path = tmp_path / "invalid.json"
    fw_path.write_text("{ invalid json }")

    with pytest.raises(ValueError, match="Invalid JSON format"):
        load_checklist(tmp_path, "invalid")
