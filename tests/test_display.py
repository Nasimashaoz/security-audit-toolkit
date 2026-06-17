from core.display import console, print_header, print_item, print_summary

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {"id": "C1", "title": "Check 1", "risk": "CRITICAL", "description": "A description"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] C1 - Check 1" in output
    assert "CRITICAL" in output
    assert "A description" in output

def test_print_item_default_risk():
    item = {"id": "C2", "title": "Check 2"}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "[2] C2 - Check 2" in output
    assert "MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 80.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "10" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "Score  : 80.5%" in output
