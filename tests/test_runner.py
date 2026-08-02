import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "a.json").touch()
    (tmp_path / "c.json").touch()
    (tmp_path / "b.json").touch()
    assert get_available_frameworks(tmp_path) == ["a", "b", "c"]

def test_load_checklist_success(tmp_path):
    data = {"framework": "test"}
    with open(tmp_path / "test.json", "w") as f:
        json.dump(data, f)
    result = load_checklist(tmp_path, "test")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing")
