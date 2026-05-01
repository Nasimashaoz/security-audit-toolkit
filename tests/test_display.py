from core import display

def test_print_header(capsys):
    display.print_header("1.0.0")
    captured = capsys.readouterr()
    assert "Security Audit Toolkit" in captured.out
    assert "1.0.0" in captured.out

def test_print_item(capsys):
    item = {"id": "A01", "title": "Access Control", "risk": "CRITICAL", "description": "Ensure AC is working"}
    display.print_item(1, item)
    captured = capsys.readouterr()
    assert "[1] A01 - Access Control" in captured.out
    assert "Risk" in captured.out
    assert "CRITICAL" in captured.out

def test_print_item_no_risk(capsys):
    item = {"id": "A02", "title": "No Risk"}
    display.print_item(2, item)
    captured = capsys.readouterr()
    assert "[2] A02 - No Risk" in captured.out
    assert "MEDIUM" in captured.out

def test_print_summary(capsys):
    display.print_summary(5, 3, 2, 50.0)
    captured = capsys.readouterr()
    assert "Audit Summary" in captured.out
    assert "Passed" in captured.out
    assert "Failed" in captured.out
    assert "Skipped" in captured.out
    assert "50.0%" in captured.out
