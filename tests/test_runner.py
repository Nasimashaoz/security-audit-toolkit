import pytest
from pathlib import Path
from core import runner

def test_get_available_frameworks():
    fw_dir = Path("frameworks")
    fws = runner.get_available_frameworks(fw_dir)
    assert "owasp" in fws
    assert "nist" in fws
    assert "iso27001" in fws

def test_load_checklist_success():
    fw_dir = Path("frameworks")
    data = runner.load_checklist(fw_dir, "owasp")
    assert "items" in data
    assert data["framework"] == "OWASP Top 10"

def test_load_checklist_not_found():
    fw_dir = Path("frameworks")
    with pytest.raises(FileNotFoundError):
        runner.load_checklist(fw_dir, "nonexistent_framework")
