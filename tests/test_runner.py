import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    # Create dummy framework files
    (frameworks_dir / "owasp.json").write_text("{}")
    (frameworks_dir / "nist.json").write_text("{}")

    # Add non-json file to check globbing
    (frameworks_dir / "README.md").write_text("Not a framework")

    available = get_available_frameworks(frameworks_dir)
    assert set(available) == {"owasp", "nist"}

def test_load_checklist_success(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    framework_data = {"framework": "OWASP", "items": []}
    framework_file = frameworks_dir / "owasp.json"

    with open(framework_file, "w") as f:
        json.dump(framework_data, f)

    loaded_data = load_checklist(frameworks_dir, "owasp")
    assert loaded_data == framework_data

def test_load_checklist_not_found(tmp_path):
    frameworks_dir = tmp_path / "frameworks"
    frameworks_dir.mkdir()

    with pytest.raises(FileNotFoundError) as excinfo:
        load_checklist(frameworks_dir, "nonexistent")

    assert "not found" in str(excinfo.value)
