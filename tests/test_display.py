from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {"id": "A01", "title": "Test Title", "risk": "CRITICAL", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A01 - Test Title" in output
    assert "Risk: CRITICAL" in output
    assert "Desc" in output

def test_print_item_default_risk():
    item = {"id": "A02", "title": "Test Title 2"}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "[2] A02 - Test Title 2" in output
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 3, 66.7)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 2" in output
    assert "Skipped: 3" in output
    assert "Score  : 66.7%" in output
