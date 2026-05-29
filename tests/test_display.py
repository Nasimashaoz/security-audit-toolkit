from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    # Using rich's internal console printing which captures or writes to stdout
    with console.capture() as capture:
        print_header("1.0.0")

    output = capture.get()
    assert "Security Audit Toolkit v1.0.0" in output

def test_print_item(capsys):
    item = {"id": "A01", "title": "Broken Access Control", "risk": "CRITICAL", "description": "Desc"}
    with console.capture() as capture:
        print_item(1, item)

    output = capture.get()
    assert "[1] A01 - Broken Access Control" in output
    assert "Risk:" in output
    assert "CRITICAL" in output
    assert "Desc" in output

def test_print_item_default_risk(capsys):
    item = {"id": "A02", "title": "Test Default"}
    with console.capture() as capture:
        print_item(2, item)

    output = capture.get()
    assert "MEDIUM" in output

def test_print_summary(capsys):
    with console.capture() as capture:
        print_summary(10, 2, 1, 76.9)

    output = capture.get()
    assert "Audit Summary" in output
    assert "Passed" in output
    assert "10" in output
    assert "Failed" in output
    assert "2" in output
    assert "Skipped" in output
    assert "1" in output
    assert "Score" in output
    assert "76.9%" in output
