import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    (frameworks_dir / "owasp.json").write_text("{}")
    (frameworks_dir / "nist.json").write_text("{}")

    frameworks = get_available_frameworks(frameworks_dir)
    assert set(frameworks) == {"owasp", "nist"}

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    data = {"framework": "test_fw", "items": [{"id": "1", "title": "test"}]}
    with open(frameworks_dir / "test_fw.json", "w") as f:
        json.dump(data, f)

    loaded = load_checklist(frameworks_dir, "test_fw")
    assert loaded == data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found at"):
        load_checklist(frameworks_dir, "missing")
