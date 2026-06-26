import pytest
from pathlib import Path
import json

from core.runner import get_available_frameworks, load_checklist


def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    (frameworks_dir / "owasp.json").touch()
    (frameworks_dir / "nist.json").touch()
    (frameworks_dir / "not_a_framework.txt").touch()

    frameworks = get_available_frameworks(frameworks_dir)
    assert set(frameworks) == {"owasp", "nist"}


def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    fw_path = frameworks_dir / "owasp.json"

    data = {"framework": "OWASP", "items": [{"id": "A01"}]}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(frameworks_dir, "owasp")
    assert loaded_data == data


def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(frameworks_dir, "missing")
