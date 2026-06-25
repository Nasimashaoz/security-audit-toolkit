import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Setup dummy frameworks
    (tmp_path / "test1.json").write_text("{}")
    (tmp_path / "test2.json").write_text("{}")

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    data = {"framework": "Test"}
    (tmp_path / "test_fw.json").write_text(json.dumps(data))

    result = load_checklist(tmp_path, "test_fw")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(tmp_path, "missing")
