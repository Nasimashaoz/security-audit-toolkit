import pytest
from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output


def test_print_item():
    item = {
        "id": "T1",
        "title": "Test Title",
        "description": "Test Desc",
        "risk": "HIGH"
    }
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()

    assert "[1] T1 - Test Title" in output
    assert "Risk: HIGH" in output
    assert "Test Desc" in output


def test_print_item_default_risk():
    item = {
        "id": "T2",
        "title": "Default Risk Title",
    }
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()

    assert "[2] T2 - Default Risk Title" in output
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
