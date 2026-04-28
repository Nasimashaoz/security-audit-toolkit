import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    # Create dummy framework files
    (frameworks_dir / "test1.json").write_text("{}")
    (frameworks_dir / "test2.json").write_text("{}")
    (frameworks_dir / "not_framework.txt").write_text("")

    frameworks = get_available_frameworks(frameworks_dir)
    assert len(frameworks) == 2
    assert "test1" in frameworks
    assert "test2" in frameworks


def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    test_data = {"framework": "test", "items": []}
    (frameworks_dir / "test.json").write_text(json.dumps(test_data))

    data = load_checklist(frameworks_dir, "test")
    assert data == test_data


def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError):
        load_checklist(frameworks_dir, "nonexistent")
