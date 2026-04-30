import pytest
from unittest.mock import MagicMock
from core.display import print_header, print_item, print_summary, console

@pytest.fixture
def mock_console_print(monkeypatch):
    mock = MagicMock()
    monkeypatch.setattr(console, "print", mock)
    return mock

def test_print_header(mock_console_print):
    print_header("1.0.0")
    assert mock_console_print.called
    args = mock_console_print.call_args[0][0]
    assert "Security Audit Toolkit v1.0.0" in str(args.renderable)

def test_print_item(mock_console_print):
    item = {"id": "A01", "title": "Test Title", "risk": "CRITICAL", "description": "Test description"}
    print_item(1, item)
    assert mock_console_print.call_count == 3

    # Check that basic formatting strings were printed
    calls = mock_console_print.call_args_list
    assert "[bold][1] A01 - Test Title[/bold]" in str(calls[0][0][0])
    assert "Risk: [red]CRITICAL[/red]" in str(calls[1][0][0])
    assert "[dim]Test description[/dim]" in str(calls[2][0][0])

def test_print_item_missing_fields(mock_console_print):
    item = {"id": "A02", "title": "Test Title 2"}
    print_item(2, item)
    assert mock_console_print.call_count == 3
    calls = mock_console_print.call_args_list
    assert "[bold][2] A02 - Test Title 2[/bold]" in str(calls[0][0][0])
    assert "Risk: [yellow]MEDIUM[/yellow]" in str(calls[1][0][0])
    assert "[dim][/dim]" in str(calls[2][0][0])

def test_print_summary(mock_console_print):
    print_summary(5, 2, 1, 85.5)
    assert mock_console_print.call_count == 5
    calls = mock_console_print.call_args_list
    assert "Audit Summary" in str(calls[0][0][0].renderable)
    assert "Passed :" in str(calls[1][0][0])
    assert "5" in str(calls[1][0][0])
    assert "Failed :" in str(calls[2][0][0])
    assert "2" in str(calls[2][0][0])
    assert "Skipped:" in str(calls[3][0][0])
    assert "1" in str(calls[3][0][0])
    assert "Score  : 85.5%" in str(calls[4][0][0])
