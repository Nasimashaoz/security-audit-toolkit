import json
import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist


def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "notjson.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}


def test_load_checklist_success(tmp_path):
    framework_file = tmp_path / "my_framework.json"
    data = {"framework": "My Framework", "items": []}
    with open(framework_file, "w") as f:
        json.dump(data, f)

    loaded = load_checklist(tmp_path, "my_framework")
    assert loaded == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as exc_info:
        load_checklist(tmp_path, "nonexistent")
    assert "Framework 'nonexistent' not found" in str(exc_info.value)
