from pathlib import Path
import pytest
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Create some mock framework files
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_fw.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "testfw.json"
    fw_path.write_text('{"framework": "TEST", "items": []}')

    data = load_checklist(tmp_path, "testfw")
    assert data["framework"] == "TEST"

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as exc_info:
        load_checklist(tmp_path, "nonexistent")

    assert "nonexistent" in str(exc_info.value)
