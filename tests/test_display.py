from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {"id": "ID1", "title": "Title1", "risk": "HIGH", "description": "Desc1"}
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] ID1 - Title1" in output
    assert "Risk:" in output
    assert "HIGH" in output
    assert "Desc1" in output

def test_print_item_default_risk():
    item = {"id": "ID2", "title": "Title2"}
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "MEDIUM" in output # default risk

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 85.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "10" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "Score  : 85.5%" in output
