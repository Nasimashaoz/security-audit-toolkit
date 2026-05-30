from core import display


def test_print_header(capsys):
    display.print_header("1.2.3")
    captured = capsys.readouterr()
    assert "Security Audit Toolkit" in captured.out
    assert "1.2.3" in captured.out


def test_print_item(capsys):
    item = {"id": "A01", "title": "Test Title", "description": "Test Description"}
    display.print_item(1, item)
    captured = capsys.readouterr()

    assert "[1]" in captured.out
    assert "A01" in captured.out
    assert "Test Title" in captured.out
    assert "Risk" in captured.out
    assert "MEDIUM" in captured.out # Default risk
    assert "Test Description" in captured.out


def test_print_item_custom_risk(capsys):
    item = {"id": "A01", "title": "Test Title", "risk": "CRITICAL"}
    display.print_item(2, item)
    captured = capsys.readouterr()

    assert "[2]" in captured.out
    assert "CRITICAL" in captured.out


def test_print_summary(capsys):
    display.print_summary(10, 2, 3, 85.5)
    captured = capsys.readouterr()

    assert "Audit Summary" in captured.out
    assert "Passed" in captured.out
    assert "10" in captured.out
    assert "Failed" in captured.out
    assert "2" in captured.out
    assert "Skipped" in captured.out
    assert "3" in captured.out
    assert "Score" in captured.out
    assert "85.5%" in captured.out
