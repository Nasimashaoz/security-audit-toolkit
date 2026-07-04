import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").write_text("{}")
    (tmp_path / "fw2.json").write_text("{}")

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    data = {"framework": "Test"}
    (tmp_path / "test.json").write_text(json.dumps(data))

    result = load_checklist(tmp_path, "test")
    assert result == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing")
