import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Create some dummy json files
    (tmp_path / "framework1.json").touch()
    (tmp_path / "framework2.json").touch()
    (tmp_path / "not_a_framework.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert sorted(frameworks) == ["framework1", "framework2"]

def test_load_checklist_success(tmp_path):
    framework_file = tmp_path / "owasp.json"
    dummy_data = {"framework": "OWASP", "items": [{"id": "1", "title": "Test"}]}
    with open(framework_file, "w") as f:
        json.dump(dummy_data, f)

    data = load_checklist(tmp_path, "owasp")
    assert data == dummy_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")
