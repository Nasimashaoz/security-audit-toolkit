import pytest
import json
from pathlib import Path
from core import runner


def test_get_available_frameworks(tmp_path):
    # Setup dummy JSONs
    (tmp_path / "test1.json").write_text("{}")
    (tmp_path / "test2.json").write_text("{}")
    (tmp_path / "not_json.txt").write_text("{}")

    frameworks = runner.get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}


def test_get_available_frameworks_empty(tmp_path):
    frameworks = runner.get_available_frameworks(tmp_path)
    assert frameworks == []


def test_load_checklist_success(tmp_path):
    data = {"framework": "Test FW", "version": "1.0", "items": []}
    (tmp_path / "dummy.json").write_text(json.dumps(data))

    loaded = runner.load_checklist(tmp_path, "dummy")
    assert loaded == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(tmp_path, "missing")
