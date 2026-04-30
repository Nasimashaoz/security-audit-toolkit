import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
import json
import tempfile
import os

@pytest.fixture
def temp_frameworks_dir():
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        # Create a valid framework
        with open(temp_path / "valid_framework.json", "w") as f:
            json.dump({"framework": "VALID", "items": []}, f)
        yield temp_path

def test_get_available_frameworks(temp_frameworks_dir):
    frameworks = get_available_frameworks(temp_frameworks_dir)
    assert "valid_framework" in frameworks
    assert len(frameworks) == 1

def test_load_checklist_success(temp_frameworks_dir):
    data = load_checklist(temp_frameworks_dir, "valid_framework")
    assert data["framework"] == "VALID"

def test_load_checklist_not_found(temp_frameworks_dir):
    with pytest.raises(FileNotFoundError):
        load_checklist(temp_frameworks_dir, "nonexistent")
