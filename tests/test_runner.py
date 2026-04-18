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

    mock_data = {"framework": "Test Framework", "items": []}
    (frameworks_dir / "test.json").write_text(json.dumps(mock_data))

    data = load_checklist(frameworks_dir, "test")
    assert data == mock_data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found"):
        load_checklist(frameworks_dir, "missing")
