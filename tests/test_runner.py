import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    (frameworks_dir / "owasp.json").touch()
    (frameworks_dir / "nist.json").touch()

    frameworks = get_available_frameworks(frameworks_dir)
    assert set(frameworks) == {"owasp", "nist"}

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()
    checklist_path = frameworks_dir / "test.json"
    checklist_path.write_text('{"framework": "Test"}')

    data = load_checklist(frameworks_dir, "test")
    assert data == {"framework": "Test"}

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(frameworks_dir, "missing")
