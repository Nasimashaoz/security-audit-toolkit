import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "mockfw.json"
    data = {"framework": "MockFW", "items": []}
    fw_path.write_text(json.dumps(data))

    loaded = load_checklist(tmp_path, "mockfw")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(tmp_path, "missing")
