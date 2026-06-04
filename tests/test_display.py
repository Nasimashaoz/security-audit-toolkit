from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")
    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "HIGH",
        "description": "Failures typically lead to..."
    }
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A01 - Broken Access Control" in output
    assert "Risk: HIGH" in output
    assert "Failures typically lead to..." in output

def test_print_item_default_risk():
    item = {
        "id": "A02",
        "title": "Something else",
        "description": "Default risk test"
    }
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "[2] A02 - Something else" in output
    assert "Risk: MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(5, 2, 1, 62.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 62.5%" in output
