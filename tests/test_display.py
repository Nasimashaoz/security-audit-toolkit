from core import display
from rich.console import Console

def test_print_header():
    console = display.console
    with console.capture() as capture:
        display.print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    console = display.console
    item = {"id": "A01", "title": "Test Title", "description": "Test Desc", "risk": "CRITICAL"}
    with console.capture() as capture:
        display.print_item(1, item)
    output = capture.get()
    assert "[1] A01 - Test Title" in output
    assert "Risk: CRITICAL" in output
    assert "Test Desc" in output

def test_print_summary():
    console = display.console
    with console.capture() as capture:
        display.print_summary(10, 2, 1, 85.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 85.5%" in output
