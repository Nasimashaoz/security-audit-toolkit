import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path: Path):
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path: Path):
    fw_path = tmp_path / "owasp.json"
    test_data = {"framework": "OWASP", "items": []}
    with open(fw_path, "w") as f:
        json.dump(test_data, f)

    data = load_checklist(tmp_path, "owasp")
    assert data == test_data

def test_load_checklist_not_found(tmp_path: Path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing' not found at"):
        load_checklist(tmp_path, "missing")
