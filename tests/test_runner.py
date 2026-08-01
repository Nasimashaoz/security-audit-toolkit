import json
import pytest
from core.runner import get_available_frameworks, load_checklist


def test_get_available_frameworks_success(tmp_path):
    (tmp_path / "fw1.json").write_text("{}")
    (tmp_path / "fw2.json").write_text("{}")
    (tmp_path / "fw3.json").write_text("{}")
    assert get_available_frameworks(tmp_path) == ["fw1", "fw2", "fw3"]


def test_get_available_frameworks_empty(tmp_path):
    assert get_available_frameworks(tmp_path) == []


def test_load_checklist_success(tmp_path):
    (tmp_path / "owasp.json").write_text(json.dumps({"framework": "OWASP"}))
    assert load_checklist(tmp_path, "owasp") == {"framework": "OWASP"}


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")
