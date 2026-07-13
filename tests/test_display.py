from core.display import print_header, print_item, print_summary, console

def test_print_header():
    with console.capture() as capture:
        print_header("1.2.3")

    output = capture.get()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item():
    item_with_risk = {"id": "1", "title": "Test Item", "risk": "CRITICAL", "description": "Desc"}
    item_without_risk = {"id": "2", "title": "Test No Risk", "description": "Desc"}

    with console.capture() as capture:
        print_item(1, item_with_risk)
        print_item(2, item_without_risk)

    output = capture.get()

    assert "[1] 1 - Test Item" in output
    assert "Risk: CRITICAL" in output
    assert "Desc" in output

    assert "[2] 2 - Test No Risk" in output
    assert "Risk: MEDIUM" in output # default risk

def test_print_summary():
    with console.capture() as capture:
        print_summary(5, 2, 3, 50.0)

    output = capture.get()

    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 3" in output
    assert "Score  : 50.0%" in output
