from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    console.begin_capture()
    print_header("1.0.0")
    output = console.end_capture()
    assert "Security Audit Toolkit v1.0.0" in output

def test_print_item():
    console.begin_capture()
    item = {"id": "A01", "title": "Test", "risk": "CRITICAL", "description": "Desc"}
    print_item(1, item)
    output = console.end_capture()
    assert "A01 - Test" in output
    assert "CRITICAL" in output
    assert "Desc" in output

def test_print_item_default_risk():
    console.begin_capture()
    item = {"id": "A02", "title": "Test 2"}
    print_item(2, item)
    output = console.end_capture()
    assert "A02 - Test 2" in output
    assert "MEDIUM" in output

def test_print_summary():
    console.begin_capture()
    print_summary(10, 2, 1, 76.5)
    output = console.end_capture()
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "10" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "76.5%" in output
