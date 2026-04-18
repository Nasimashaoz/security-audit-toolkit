import pytest
from core.display import print_header, print_item, print_summary, console
from rich.console import Console

@pytest.fixture
def capture_console():
    return Console(force_terminal=False)

def test_print_header(capsys, monkeypatch):
    test_console = Console(force_terminal=False)
    monkeypatch.setattr("core.display.console", test_console)

    print_header("1.0.0")

    captured = capsys.readouterr()
    assert "Security Audit Toolkit v1.0.0" in captured.out

def test_print_item(capsys, monkeypatch):
    test_console = Console(force_terminal=False)
    monkeypatch.setattr("core.display.console", test_console)

    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Test description"
    }

    print_item(1, item)

    captured = capsys.readouterr()
    assert "[1] A01 - Broken Access Control" in captured.out
    assert "Risk: CRITICAL" in captured.out
    assert "Test description" in captured.out

def test_print_summary(capsys, monkeypatch):
    test_console = Console(force_terminal=False)
    monkeypatch.setattr("core.display.console", test_console)

    print_summary(10, 2, 1, 85.5)

    captured = capsys.readouterr()
    assert "Audit Summary" in captured.out
    assert "Passed : 10" in captured.out
    assert "Failed : 2" in captured.out
    assert "Skipped: 1" in captured.out
    assert "Score  : 85.5%" in captured.out
