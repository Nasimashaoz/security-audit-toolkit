from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    assert "Security Audit Toolkit v1.2.3" in capture.get()

def test_print_item():
    item = {"id": "A1", "title": "Test", "risk": "CRITICAL", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    out = capture.get()
    assert "[1] A1 - Test" in out
    assert "Risk: CRITICAL" in out
    assert "Desc" in out

def test_print_item_default_risk():
    item = {"id": "A2", "title": "Test2"}
    with console.capture() as capture:
        print_item(2, item)
    out = capture.get()
    assert "Risk: MEDIUM" in out

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 76.9)
    out = capture.get()
    assert "Audit Summary" in out
    assert "Passed :" in out
    assert "10" in out
    assert "Failed :" in out
    assert "2" in out
    assert "Skipped:" in out
    assert "1" in out
    assert "Score  : 76.9%" in out
