import pytest
from core.display import print_header, print_item, print_summary, console
from unittest.mock import patch
from io import StringIO

def test_print_header():
    # we can use rich Console's capture capability
    with console.capture() as capture:
        print_header("9.9.9")
    output = capture.get()
    assert "Security Audit Toolkit v9.9.9" in output

def test_print_item():
    item = {"id": "A01", "title": "Access Control", "risk": "CRITICAL", "description": "Some description."}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A01 - Access Control" in output
    assert "Risk:" in output
    assert "CRITICAL" in output
    assert "Some description." in output

def test_print_item_default_risk():
    item = {"id": "A02", "title": "Missing Risk", "description": ""}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "[2] A02 - Missing Risk" in output
    assert "MEDIUM" in output # default risk

def test_print_summary():
    with console.capture() as capture:
        print_summary(passed=5, failed=3, skipped=2, score=50.0)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 3" in output
    assert "Skipped: 2" in output
    assert "Score  : 50.0%" in output
