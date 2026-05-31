import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
import sat

def test_get_available_frameworks():
    # sat.FRAMEWORKS_DIR comes from our real package config
    frameworks = get_available_frameworks(sat.FRAMEWORKS_DIR)
    assert isinstance(frameworks, list)
    assert "owasp" in frameworks
    assert "nist" in frameworks
    assert "iso27001" in frameworks

def test_load_checklist_success():
    data = load_checklist(sat.FRAMEWORKS_DIR, "owasp")
    assert isinstance(data, dict)
    assert "framework" in data
    assert "items" in data
    assert isinstance(data["items"], list)
    assert len(data["items"]) == 10

def test_load_checklist_not_found():
    with pytest.raises(FileNotFoundError) as exc_info:
        load_checklist(sat.FRAMEWORKS_DIR, "nonexistent")
    assert "Framework 'nonexistent' not found at" in str(exc_info.value)
