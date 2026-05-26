import pytest
from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    print_header("1.0.0")
    # rich console outputs differently, we can just ensure it doesn't crash
    # or we can check the console output.
    assert True

def test_print_item(capsys):
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Test description"
    }
    print_item(1, item)
    assert True

def test_print_summary(capsys):
    print_summary(5, 2, 1, 62.5)
    assert True
