import pytest
from core.display import print_header, print_item, print_summary, console
import io
from rich.console import Console

def test_print_header(monkeypatch):
    buf = io.StringIO()
    test_console = Console(file=buf, force_terminal=False)
    monkeypatch.setattr("core.display.console", test_console)

    print_header("1.0.0")

    output = buf.getvalue()
    assert "Security Audit Toolkit v1.0.0" in output


def test_print_item(monkeypatch):
    buf = io.StringIO()
    test_console = Console(file=buf, force_terminal=False)
    monkeypatch.setattr("core.display.console", test_console)

    item = {"id": "A1", "title": "Test Title", "risk": "HIGH", "description": "Test Desc"}
    print_item(1, item)

    output = buf.getvalue()
    assert "[1] A1 - Test Title" in output
    assert "Risk: HIGH" in output
    assert "Test Desc" in output


def test_print_summary(monkeypatch):
    buf = io.StringIO()
    test_console = Console(file=buf, force_terminal=False)
    monkeypatch.setattr("core.display.console", test_console)

    print_summary(5, 2, 1, 62.5)

    output = buf.getvalue()
    assert "Audit Summary" in output
    assert "Passed : 5" in output
    assert "Failed : 2" in output
    assert "Skipped: 1" in output
    assert "Score  : 62.5%" in output
