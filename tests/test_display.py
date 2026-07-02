from core import display

def test_print_header():
    with display.console.capture() as capture:
        display.print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {"id": "C01", "title": "Access Control", "risk": "CRITICAL", "description": "Desc"}
    with display.console.capture() as capture:
        display.print_item(1, item)
    output = capture.get()
    assert "[1] C01 - Access Control" in output
    assert "Risk: CRITICAL" in output
    assert "Desc" in output

def test_print_item_defaults():
    item = {"id": "C02", "title": "Test Title"}
    with display.console.capture() as capture:
        display.print_item(2, item)
    output = capture.get()
    assert "[2] C02 - Test Title" in output
    assert "Risk: MEDIUM" in output
    assert "Risk: white" not in output

def test_print_item_unknown_risk():
    item = {"id": "C03", "title": "Test", "risk": "UNKNOWN"}
    with display.console.capture() as capture:
        display.print_item(3, item)
    output = capture.get()
    assert "UNKNOWN" in output

def test_print_summary():
    with display.console.capture() as capture:
        display.print_summary(10, 2, 3, 85.5)
    output = capture.get()
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 3" in output
    assert "Score  : 85.5%" in output
