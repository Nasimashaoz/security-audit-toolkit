import pytest
from pathlib import Path
import json
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "f1.json").touch()
    (tmp_path / "f2.json").touch()
    (tmp_path / "not_a_framework.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"f1", "f2"}

def test_load_checklist_success(tmp_path):
    path = tmp_path / "testfw.json"
    data = {"framework": "Test FW", "items": []}
    with open(path, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(tmp_path, "testfw")
    assert loaded["framework"] == "Test FW"

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as excinfo:
        load_checklist(tmp_path, "missing")
    assert "not found" in str(excinfo.value)
