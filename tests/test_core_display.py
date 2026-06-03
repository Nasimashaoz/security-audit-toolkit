from core.display import console, print_header, print_item, print_summary

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    out = capture.get()
    assert "Security Audit Toolkit v1.2.3" in out

def test_print_item():
    item = {"id": "A01", "title": "Test Title", "description": "Test Desc", "risk": "CRITICAL"}
    with console.capture() as capture:
        print_item(1, item)
    out = capture.get()
    assert "[1] A01 - Test Title" in out
    assert "Risk:" in out
    assert "CRITICAL" in out
    assert "Test Desc" in out

def test_print_item_default_risk():
    item = {"id": "A02", "title": "Test Title 2"}
    with console.capture() as capture:
        print_item(2, item)
    out = capture.get()
    assert "[2] A02 - Test Title 2" in out
    assert "MEDIUM" in out

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 75.5)
    out = capture.get()
    assert "Audit Summary" in out
    assert "Passed :" in out
    assert "10" in out
    assert "Failed :" in out
    assert "2" in out
    assert "Skipped:" in out
    assert "1" in out
    assert "Score  : 75.5%" in out
