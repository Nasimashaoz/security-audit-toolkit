import pytest
from unittest.mock import patch
from io import StringIO
from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {
        "id": "T01",
        "title": "Test Title",
        "risk": "HIGH",
        "description": "Test description"
    }
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] T01 - Test Title" in output
    assert "Risk: HIGH" in output
    assert "Test description" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(passed=5, failed=2, skipped=1, score=62.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 62.5%" in output
