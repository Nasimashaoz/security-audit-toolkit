import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

def test_get_available_frameworks(tmp_path):
    # create some dummy json files
    (tmp_path / "fw1.json").write_text('{}')
    (tmp_path / "fw2.json").write_text('{}')

    frameworks = get_available_frameworks(tmp_path)
    assert set(frameworks) == {"fw1", "fw2"}

def test_load_checklist(tmp_path):
    # write valid json
    (tmp_path / "valid.json").write_text('{"framework": "Test", "items": []}')

    data = load_checklist(tmp_path, "valid")
    assert data["framework"] == "Test"
    assert data["items"] == []

def test_load_checklist_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_checklist(tmp_path, "missing")

def test_load_checklist_actual_frameworks():
    # Test loading actual frameworks in repo
    frameworks_dir = Path(__file__).parent.parent / "frameworks"
    fws = get_available_frameworks(frameworks_dir)
    assert "owasp" in fws
    assert "nist" in fws
    assert "iso27001" in fws

    for fw in fws:
        data = load_checklist(frameworks_dir, fw)
        assert "items" in data
