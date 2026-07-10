import pytest
from core.display import print_header, print_item, print_summary, console
from rich.panel import Panel

def test_print_header():
    with console.capture() as capture:
        print_header("1.0.0")

    result = capture.get()
    assert "Security Audit Toolkit v1.0.0" in result

def test_print_item():
    item_medium = {"id": "A01", "title": "Test Title", "risk": "MEDIUM", "description": "Test Desc"}
    with console.capture() as capture:
        print_item(1, item_medium)

    result = capture.get()
    assert "[1] A01 - Test Title" in result
    assert "Risk:" in result
    assert "MEDIUM" in result
    assert "Test Desc" in result

def test_print_item_no_risk():
    item_no_risk = {"id": "A02", "title": "Test No Risk"}
    with console.capture() as capture:
        print_item(2, item_no_risk)

    result = capture.get()
    assert "[2] A02 - Test No Risk" in result
    assert "Risk:" in result
    assert "MEDIUM" in result

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 76.9)

    result = capture.get()
    assert "Audit Summary" in result
    assert "Passed :" in result
    assert "10" in result
    assert "Failed :" in result
    assert "2" in result
    assert "Skipped:" in result
    assert "1" in result
    assert "Score  : 76.9%" in result
