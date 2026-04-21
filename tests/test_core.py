import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
import json

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    (frameworks_dir / "owasp.json").touch()
    (frameworks_dir / "nist.json").touch()
    (frameworks_dir / "random.txt").touch()

    frameworks = get_available_frameworks(frameworks_dir)
    assert set(frameworks) == {"owasp", "nist"}

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    fw_file = frameworks_dir / "testfw.json"
    data = {"framework": "Test FW", "items": []}
    fw_file.write_text(json.dumps(data))

    loaded_data = load_checklist(frameworks_dir, "testfw")
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    with pytest.raises(FileNotFoundError):
        load_checklist(frameworks_dir, "nonexistent")
