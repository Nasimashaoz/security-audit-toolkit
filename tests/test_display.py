import pytest
from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.0.0")
    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output

def test_print_item():
    item1 = {"id": "1.1", "title": "Test Title", "risk": "CRITICAL", "description": "Test Desc"}
    with console.capture() as capture:
        print_item(1, item1)
    output = capture.get()
    assert "[1] 1.1 - Test Title" in output
    assert "Risk:" in output
    assert "CRITICAL" in output
    assert "Test Desc" in output

    item2 = {"id": "1.2", "title": "No Risk Item"}
    with console.capture() as capture:
        print_item(2, item2)
    output = capture.get()
    assert "MEDIUM" in output # default

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 76.9)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed" in output
    assert "10" in output
    assert "Failed" in output
    assert "2" in output
    assert "Skipped" in output
    assert "1" in output
    assert "Score" in output
    assert "76.9%" in output
