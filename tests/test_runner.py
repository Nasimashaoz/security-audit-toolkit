import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
import json

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    # Create some dummy framework files
    (frameworks_dir / "test1.json").write_text("{}")
    (frameworks_dir / "test2.json").write_text("{}")

    frameworks = get_available_frameworks(frameworks_dir)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    checklist_data = {"framework": "test1", "items": []}
    (frameworks_dir / "test1.json").write_text(json.dumps(checklist_data))

    result = load_checklist(frameworks_dir, "test1")
    assert result == checklist_data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(frameworks_dir, "missing")
