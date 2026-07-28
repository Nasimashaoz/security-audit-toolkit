import pytest
from pathlib import Path
import json
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # Setup mock frameworks directory
    fw1 = tmp_path / "fw1.json"
    fw2 = tmp_path / "fw2.json"
    fw1.write_text("{}")
    fw2.write_text("{}")

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_path = tmp_path / "valid_fw.json"
    data = {"framework": "Valid", "items": []}
    with open(fw_path, "w") as f:
        json.dump(data, f)

    loaded_data = load_checklist(tmp_path, "valid_fw")
    assert loaded_data == data

def test_load_checklist_missing(tmp_path):
    with pytest.raises(FileNotFoundError, match="not found"):
        load_checklist(tmp_path, "missing_fw")
