import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist

FRAMEWORKS_DIR = Path(__file__).parent.parent / "frameworks"

def test_get_available_frameworks():
    frameworks = get_available_frameworks(FRAMEWORKS_DIR)
    assert isinstance(frameworks, list)
    assert "owasp" in frameworks
    assert "nist" in frameworks
    assert "iso27001" in frameworks

def test_load_checklist_valid():
    data = load_checklist(FRAMEWORKS_DIR, "owasp")
    assert isinstance(data, dict)
    assert "framework" in data
    assert data["framework"] == "OWASP Top 10"
    assert "items" in data
    assert len(data["items"]) > 0

def test_load_checklist_invalid():
    with pytest.raises(FileNotFoundError):
        load_checklist(FRAMEWORKS_DIR, "nonexistent")
