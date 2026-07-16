import pytest
from pathlib import Path
from core import runner

def test_get_available_frameworks(tmp_path):
    (tmp_path / "framework1.json").touch()
    (tmp_path / "framework2.json").touch()
    (tmp_path / "not_framework.txt").touch()

    frameworks = runner.get_available_frameworks(tmp_path)
    assert set(frameworks) == {"framework1", "framework2"}

def test_load_checklist_success(tmp_path):
    import json
    data = {"framework": "Test", "items": []}
    with open(tmp_path / "testfw.json", "w") as f:
        json.dump(data, f)

    loaded_data = runner.load_checklist(tmp_path, "testfw")
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as exc_info:
        runner.load_checklist(tmp_path, "missingfw")
    assert "not found" in str(exc_info.value)
