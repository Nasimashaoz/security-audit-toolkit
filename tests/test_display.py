import pytest
from core.display import console, print_header, print_item, print_summary

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item_with_risk = {"id": "T01", "title": "Test Item 1", "risk": "CRITICAL", "description": "A desc"}
    with console.capture() as capture:
        print_item(1, item_with_risk)
    output = capture.get()
    assert "[1] T01 - Test Item 1" in output
    assert "Risk: CRITICAL" in output
    assert "A desc" in output

    item_without_risk = {"id": "T02", "title": "Test Item 2"}
    with console.capture() as capture:
        print_item(2, item_without_risk)
    output = capture.get()
    assert "[2] T02 - Test Item 2" in output
    assert "Risk: MEDIUM" in output # default risk

    item_with_unknown_risk = {"id": "T03", "title": "Test Item 3", "risk": "UNKNOWN"}
    with console.capture() as capture:
        print_item(3, item_with_unknown_risk)
    output = capture.get()
    assert "[3] T03 - Test Item 3" in output
    assert "Risk: UNKNOWN" in output


def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 5, 2, 75.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 5" in output
    assert "Skipped: 2" in output
    assert "Score  : 75.5%" in output
