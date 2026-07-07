import pytest
import json
from pathlib import Path
from core import runner


def test_get_available_frameworks(tmp_path):
    # Setup mock framework directory
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = runner.get_available_frameworks(tmp_path)
    assert sorted(frameworks) == ["test1", "test2"]


def test_load_checklist_success(tmp_path):
    # Setup mock framework
    fw_path = tmp_path / "testfw.json"
    data = {"framework": "Test FW", "items": [{"id": "T1"}]}
    fw_path.write_text(json.dumps(data))

    loaded = runner.load_checklist(tmp_path, "testfw")
    assert loaded == data
    assert loaded["framework"] == "Test FW"


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as excinfo:
        runner.load_checklist(tmp_path, "nonexistent")
    assert "not found" in str(excinfo.value)
