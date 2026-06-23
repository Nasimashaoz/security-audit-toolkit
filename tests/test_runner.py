import pytest
import json
from pathlib import Path
from core import runner


def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks
    (tmp_path / "mock1.json").touch()
    (tmp_path / "mock2.json").touch()

    frameworks = runner.get_available_frameworks(tmp_path)
    assert set(frameworks) == {"mock1", "mock2"}

def test_load_checklist_success(tmp_path):
    mock_data = {"framework": "TEST", "items": []}
    mock_file = tmp_path / "testfw.json"

    with open(mock_file, "w") as f:
        json.dump(mock_data, f)

    loaded = runner.load_checklist(tmp_path, "testfw")
    assert loaded == mock_data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'nonexistent' not found at"):
        runner.load_checklist(tmp_path, "nonexistent")
