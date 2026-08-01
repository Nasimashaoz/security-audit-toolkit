import pytest
from core.display import print_header, print_item, print_summary, console


def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    out = capture.get()
    assert "Security Audit Toolkit v1.2.3" in out


def test_print_item():
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Ensure access controls."
    }
    with console.capture() as capture:
        print_item(1, item)
    out = capture.get()
    assert "[1] A01 - Broken Access Control" in out
    assert "Risk: CRITICAL" in out
    assert "Ensure access controls." in out


def test_print_item_default_risk():
    item = {
        "id": "A02",
        "title": "Cryptographic Failures"
    }
    with console.capture() as capture:
        print_item(2, item)
    out = capture.get()
    assert "[2] A02 - Cryptographic Failures" in out
    assert "Risk: MEDIUM" in out


def test_print_summary():
    with console.capture() as capture:
        print_summary(passed=5, failed=2, skipped=1, score=62.5)
    out = capture.get()
    assert "Audit Summary" in out
    assert "Passed : 5" in out
    assert "Failed : 2" in out
    assert "Skipped: 1" in out
    assert "Score  : 62.5%" in out
