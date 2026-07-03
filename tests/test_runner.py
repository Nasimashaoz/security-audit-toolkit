import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    (tmp_path / "fw1.json").touch()
    (tmp_path / "fw2.json").touch()
    (tmp_path / "not_json.txt").touch()

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist_success(tmp_path):
    fw_file = tmp_path / "myfw.json"
    fw_file.write_text('{"framework": "My Framework", "items": []}')

    data = load_checklist(tmp_path, "myfw")
    assert data["framework"] == "My Framework"
    assert data["items"] == []

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missingfw")
