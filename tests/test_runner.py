import pytest
import json
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "fw3.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_file = tmp_path / "testfw.json"
    data = {"framework": "Test FW", "items": []}
    fw_file.write_text(json.dumps(data))

    loaded = load_checklist(tmp_path, "testfw")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as excinfo:
        load_checklist(tmp_path, "nonexistent")
    assert "not found" in str(excinfo.value)
