import pytest
import json
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist


def test_get_available_frameworks(tmp_path):
    # Create mock framework files
    (tmp_path / "fw1.json").write_text("{}")
    (tmp_path / "fw2.json").write_text("{}")
    (tmp_path / "not_a_framework.txt").write_text("")

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_name = "test_fw"
    fw_path = tmp_path / f"{fw_name}.json"
    data = {"framework": "Test Framework", "items": []}
    fw_path.write_text(json.dumps(data))

    loaded_data = load_checklist(tmp_path, fw_name)
    assert loaded_data == data

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Framework 'missing_fw' not found"):
        load_checklist(tmp_path, "missing_fw")
