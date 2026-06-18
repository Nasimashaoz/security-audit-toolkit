import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Create mock framework files
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_get_available_frameworks_empty(tmp_path):
    frameworks = get_available_frameworks(tmp_path)
    assert frameworks == []

def test_load_checklist_success(tmp_path):
    mock_data = {"framework": "Test FW", "items": []}
    file_path = tmp_path / "testfw.json"
    with open(file_path, "w") as f:
        json.dump(mock_data, f)

    data = load_checklist(tmp_path, "testfw")
    assert data == mock_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")
