import json
import pytest
from pathlib import Path
from core import runner


def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = runner.get_available_frameworks(tmp_path)
    assert sorted(frameworks) == ["fw1", "fw2"]


def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "my_fw.json"
    data = {"framework": "Test Framework", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    result = runner.load_checklist(tmp_path, "my_fw")
    assert result == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(tmp_path, "missing_fw")
