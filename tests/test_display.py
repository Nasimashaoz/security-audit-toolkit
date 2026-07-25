from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.0.0")
    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output

def test_print_item():
    item = {"id": "A1", "title": "Test Title", "risk": "HIGH", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A1 - Test Title" in output
    assert "Risk: HIGH" in output
    assert "Desc" in output

def test_print_item_default_risk():
    item = {"id": "A1", "title": "Test Title"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A1 - Test Title" in output
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 5, 2, 75.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 10" in output
    assert "Failed : 5" in output
    assert "Skipped: 2" in output
    assert "Score  : 75.5%" in output
