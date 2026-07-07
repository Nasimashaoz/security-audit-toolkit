import pytest
from core import display
from rich.console import Console

# Use our own console object for capturing output
test_console = Console()
# Override the module's console
display.console = test_console


def test_print_header():
    with test_console.capture() as capture:
        display.print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output


def test_print_item():
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Ensure access is secure."
    }
    with test_console.capture() as capture:
        display.print_item(1, item)
    output = capture.get()

    assert "[1] A01 - Broken Access Control" in output
    assert "Risk: CRITICAL" in output
    assert "Ensure access is secure." in output


def test_print_item_default_risk():
    item = {
        "id": "A02",
        "title": "Cryptographic Failures",
    }
    with test_console.capture() as capture:
        display.print_item(2, item)
    output = capture.get()

    assert "[2] A02 - Cryptographic Failures" in output
    assert "Risk: MEDIUM" in output


def test_print_summary():
    with test_console.capture() as capture:
        display.print_summary(passed=8, failed=1, skipped=1, score=80.0)
    output = capture.get()

    assert "Audit Summary" in output
    assert "Passed : 8" in output
    assert "Failed : 1" in output
    assert "Skipped: 1" in output
    assert "Score  : 80.0%" in output
