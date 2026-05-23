import json
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_data = {"framework": "TEST"}
    file_path = tmp_path / "testfw.json"
    file_path.write_text(json.dumps(fw_data))

    data = load_checklist(tmp_path, "testfw")
    assert data == fw_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="not found"):
        load_checklist(tmp_path, "missing_fw")
