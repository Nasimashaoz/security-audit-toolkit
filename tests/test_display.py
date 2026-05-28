from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.0.0")
    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output

def test_print_item():
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Test description"
    }
    with console.capture() as capture:
        print_item(1, item)
    output = capture.get()
    assert "[1] A01 - Broken Access Control" in output
    assert "Risk:" in output
    assert "CRITICAL" in output
    assert "Test description" in output

def test_print_item_default_risk():
    item = {
        "id": "A02",
        "title": "Test Title"
    }
    with console.capture() as capture:
        print_item(2, item)
    output = capture.get()
    assert "MEDIUM" in output

def test_print_summary():
    with console.capture() as capture:
        print_summary(passed=5, failed=2, skipped=1, score=62.5)
    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "5" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "Score  : 62.5%" in output
