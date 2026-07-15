from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {"id": "C01", "title": "Check 1", "risk": "CRITICAL", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] C01 - Check 1" in output
    assert "Risk: CRITICAL" in output
    assert "Desc" in output

def test_print_item_default_risk():
    item = {"id": "C02", "title": "Check 2"}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "[2] C02 - Check 2" in output
    assert "Risk: MEDIUM" in output # default risk

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 3, 85.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "10" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "3" in output
    assert "Score  : 85.5%" in output
