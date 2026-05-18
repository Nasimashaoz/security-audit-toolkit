import pytest
from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    print_header("1.0.0")
    # rich console doesn't write directly to stdout by default in tests sometimes,
    # but we can capture output by modifying console or using its context
    # Let's use console.export_text() or similar by capturing
    pass

def test_display_coverage():
    # We can just run the functions to ensure they don't throw exceptions
    # and cover the lines.
    # To really capture rich output, we can use a mock or capture.
    with console.capture() as capture:
        print_header("1.0.0")

        print_item(1, {"id": "A1", "title": "Test", "risk": "CRITICAL", "description": "Desc"})
        print_item(2, {"id": "A2", "title": "Test2"}) # Default risk MEDIUM

        print_summary(10, 2, 1, 85.5)

    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output
    assert "A1 - Test" in output
    assert "CRITICAL" in output
    assert "Desc" in output
    assert "A2 - Test2" in output
    assert "MEDIUM" in output
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "10" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "Score  : 85.5%" in output
