from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    with console.capture() as capture:
        print_header("2.0.0")

    out = capture.get()
    assert "Security Audit Toolkit v2.0.0" in out

def test_print_item(capsys):
    item = {"id": "ID1", "title": "Title1", "risk": "CRITICAL", "description": "Desc1"}
    with console.capture() as capture:
        print_item(1, item)

    out = capture.get()
    assert "[1] ID1 - Title1" in out
    assert "CRITICAL" in out
    assert "Desc1" in out

def test_print_item_default_risk(capsys):
    item = {"id": "ID2", "title": "Title2"}
    with console.capture() as capture:
        print_item(2, item)

    out = capture.get()
    assert "[2] ID2 - Title2" in out
    assert "MEDIUM" in out

def test_print_summary(capsys):
    with console.capture() as capture:
        print_summary(10, 2, 3, 85.5)

    out = capture.get()
    assert "Audit Summary" in out
    assert "Passed : 10" in out
    assert "Failed : 2" in out
    assert "Skipped: 3" in out
    assert "Score  : 85.5%" in out
