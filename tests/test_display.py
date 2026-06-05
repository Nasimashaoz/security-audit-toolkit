import pytest
from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Failures typically lead to unauthorized info disclosure."
    }
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A01 - Broken Access Control" in output
    assert "Risk: CRITICAL" in output
    assert "Failures typically lead to unauthorized info disclosure." in output

def test_print_item_default_risk():
    item = {
        "id": "A02",
        "title": "Cryptographic Failures"
    }
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "[2] A02 - Cryptographic Failures" in output
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(passed=5, failed=2, skipped=1, score=62.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 62.5%" in output
