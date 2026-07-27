import json
import pytest
from pathlib import Path
from core import runner


def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks dir
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_a_framework.txt").touch()

    frameworks = runner.get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}


def test_load_checklist_success(tmp_path):
    # Setup mock framework json
    fw_path = tmp_path / "testfw.json"
    data = {"framework": "testfw", "items": [{"id": "1", "title": "Test"}]}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded_data = runner.load_checklist(tmp_path, "testfw")
    assert loaded_data == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError) as exc_info:
        runner.load_checklist(tmp_path, "missingfw")

    assert "Framework 'missingfw' not found at" in str(exc_info.value)
