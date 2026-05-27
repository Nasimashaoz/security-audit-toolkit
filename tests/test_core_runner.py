import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Setup
    (tmp_path / "test1.json").touch()
    (tmp_path / "test2.json").touch()
    (tmp_path / "not_json.txt").touch()

    # Execute
    frameworks = get_available_frameworks(tmp_path)

    # Assert
    assert set(frameworks) == {"test1", "test2"}

def test_load_checklist_success(tmp_path):
    # Setup
    test_file = tmp_path / "test_framework.json"
    test_data = {"framework": "Test Framework", "items": []}
    with open(test_file, "w") as f:
        json.dump(test_data, f)

    # Execute
    data = load_checklist(tmp_path, "test_framework")

    # Assert
    assert data == test_data

def test_load_checklist_missing(tmp_path):
    # Execute & Assert
    with pytest.raises(FileNotFoundError, match="Framework 'missing_framework' not found at"):
        load_checklist(tmp_path, "missing_framework")
