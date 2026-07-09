import json
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    (frameworks_dir / "owasp.json").touch()
    (frameworks_dir / "nist.json").touch()

    available = get_available_frameworks(frameworks_dir)
    assert set(available) == {"owasp", "nist"}

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    test_file = frameworks_dir / "testfw.json"
    data = {"framework": "Test FW", "items": [{"id": "T01"}]}

    with open(test_file, "w") as f:
        json.dump(data, f)

    result = load_checklist(frameworks_dir, "testfw")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(frameworks_dir, "missing")
