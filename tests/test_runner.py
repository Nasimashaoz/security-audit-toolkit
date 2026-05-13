import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist(tmp_path):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text('{"framework": "Test FW", "items": []}')

    data = load_checklist(tmp_path, "testfw")
    assert data == {"framework": "Test FW", "items": []}

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing_fw")
