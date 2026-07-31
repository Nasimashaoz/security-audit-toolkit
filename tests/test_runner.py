import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Create some dummy json files
    (tmp_path / "z_framework.json").write_text("{}")
    (tmp_path / "a_framework.json").write_text("{}")
    (tmp_path / "not_json.txt").write_text("hello")

    frameworks = get_available_frameworks(tmp_path)
    # Output should be sorted list of stems
    assert frameworks == ["a_framework", "z_framework"]

def test_load_checklist_success(tmp_path):
    data = {"framework": "TEST", "items": []}
    (tmp_path / "test_fw.json").write_text(json.dumps(data))

    result = load_checklist(tmp_path, "test_fw")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as exc_info:
        load_checklist(tmp_path, "missing_fw")
    assert "Framework 'missing_fw' not found" in str(exc_info.value)
