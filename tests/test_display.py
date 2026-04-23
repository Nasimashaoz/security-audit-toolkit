from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    # Note: Rich output might contain escape sequences or we can use Console capture
    with console.capture() as capture:
        print_header("1.0.0")
    result = capture.get()
    assert "Security Audit Toolkit" in result
    assert "1.0.0" in result

def test_print_item():
    item = {"id": "A01", "title": "Test Title", "risk": "HIGH", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)
    result = capture.get()
    assert "[1] A01 - Test Title" in result
    assert "Risk: HIGH" in result
    assert "Desc" in result

def test_print_summary():
    with console.capture() as capture:
        print_summary(10, 2, 1, 75.5)
    result = capture.get()
    assert "Audit Summary" in result
    assert "Passed : 10" in result
    assert "Failed : 2" in result
    assert "Skipped: 1" in result
    assert "Score  : 75.5%" in result
