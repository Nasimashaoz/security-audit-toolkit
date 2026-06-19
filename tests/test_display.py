import pytest
from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit" in output
    assert "v1.2.3" in output

def test_print_item():
    item = {"id": "T1", "title": "Test Item", "description": "Desc", "risk": "CRITICAL"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] T1 - Test Item" in output
    assert "Risk: CRITICAL" in output
    assert "Desc" in output

def test_print_item_default_risk():
    item = {"id": "T1", "title": "Test Item"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(5, 2, 1, 62.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "5" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "Score  : 62.5%" in output
