import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

@pytest.fixture
def temp_frameworks_dir(tmp_path):
    fw1 = tmp_path / "fw1.json"
    fw2 = tmp_path / "fw2.json"
    fw1.write_text(json.dumps({"framework": "FW1", "items": []}))
    fw2.write_text(json.dumps({"framework": "FW2", "items": []}))
    return tmp_path

def test_get_available_frameworks(temp_frameworks_dir):
    frameworks = get_available_frameworks(temp_frameworks_dir)
    assert sorted(frameworks) == ["fw1", "fw2"]

def test_load_checklist(temp_frameworks_dir):
    data = load_checklist(temp_frameworks_dir, "fw1")
    assert data["framework"] == "FW1"

def test_load_checklist_not_found(temp_frameworks_dir):
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(temp_frameworks_dir, "missing")
