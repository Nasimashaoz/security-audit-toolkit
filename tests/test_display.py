from core import display

def test_print_header():
    with display.console.capture() as capture:
        display.print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {"id": "T1", "title": "Test Item", "risk": "CRITICAL", "description": "Test Desc"}
    with display.console.capture() as capture:
        display.print_item(1, item)
    output = capture.get()
    assert "[1] T1 - Test Item" in output
    assert "Risk: CRITICAL" in output
    assert "Test Desc" in output

def test_print_item_default_risk():
    item = {"id": "T2", "title": "Test Item 2"}
    with display.console.capture() as capture:
        display.print_item(2, item)
    output = capture.get()
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with display.console.capture() as capture:
        display.print_summary(10, 5, 2, 75.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 5" in output
    assert "Skipped: 2" in output
    assert "Score  : 75.5%" in output
