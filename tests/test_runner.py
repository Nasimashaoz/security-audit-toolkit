import pytest
from pathlib import Path
from core.runner import get_available_frameworks, load_checklist
import json

FRAMEWORKS_DIR = Path(__file__).parent.parent / "frameworks"

def test_get_available_frameworks():
    frameworks = get_available_frameworks(FRAMEWORKS_DIR)
    assert set(frameworks) == {"owasp", "nist", "iso27001"}

def test_load_checklist_success():
    data = load_checklist(FRAMEWORKS_DIR, "owasp")
    assert data["framework"] == "OWASP Top 10"
    assert "items" in data

def test_load_checklist_not_found():
    with pytest.raises(FileNotFoundError):
        load_checklist(FRAMEWORKS_DIR, "invalid_framework")
