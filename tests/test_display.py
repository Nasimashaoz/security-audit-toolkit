from core import display


def test_print_header():
    with display.console.capture() as capture:
        display.print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output


def test_print_item():
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Verify access control."
    }
    with display.console.capture() as capture:
        display.print_item(1, item)
    output = capture.get()

    assert "[1] A01 - Broken Access Control" in output
    assert "Risk: CRITICAL" in output
    assert "Verify access control." in output


def test_print_item_default_risk():
    item = {
        "id": "A02",
        "title": "Test Default Risk"
        # No description or risk provided
    }
    with display.console.capture() as capture:
        display.print_item(2, item)
    output = capture.get()

    assert "[2] A02 - Test Default Risk" in output
    assert "Risk: MEDIUM" in output


def test_print_summary():
    with display.console.capture() as capture:
        display.print_summary(passed=5, failed=2, skipped=1, score=62.5)
    output = capture.get()

    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 62.5%" in output
