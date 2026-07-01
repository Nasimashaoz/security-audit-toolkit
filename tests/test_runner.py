import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist


def test_get_available_frameworks(tmp_path):
    # Create some mock framework JSON files
    (tmp_path / "mock_fw1.json").write_text("{}")
    (tmp_path / "mock_fw2.json").write_text("{}")

    frameworks = get_available_frameworks(tmp_path)

    assert set(frameworks) == {"mock_fw1", "mock_fw2"}


def test_load_checklist_success(tmp_path):
    # Create a mock checklist
    data = {"framework": "Mock", "items": []}
    file_path = tmp_path / "mock.json"
    with open(file_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "mock")
    assert loaded_data == data


def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "nonexistent")
