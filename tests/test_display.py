import pytest
from unittest.mock import patch
from rich.panel import Panel
from core.display import print_header, print_item, print_summary

@patch('core.display.console')
def test_print_header(mock_console):
    print_header("1.0.0")
    mock_console.print.assert_called_once()
    args, kwargs = mock_console.print.call_args
    assert isinstance(args[0], Panel)
    assert "Security Audit Toolkit v1.0.0" in str(args[0].renderable)

@patch('core.display.console')
def test_print_item(mock_console):
    item = {"id": "A01", "title": "Test Item", "risk": "CRITICAL", "description": "Test Desc"}
    print_item(1, item)
    assert mock_console.print.call_count == 3

    calls = mock_console.print.call_args_list
    assert "[1] A01 - Test Item" in str(calls[0][0][0])
    assert "Risk: [red]CRITICAL[/red]" in str(calls[1][0][0])
    assert "Test Desc" in str(calls[2][0][0])

@patch('core.display.console')
def test_print_summary(mock_console):
    print_summary(10, 2, 1, 80.5)
    assert mock_console.print.call_count == 5

    calls = mock_console.print.call_args_list
    assert isinstance(calls[0][0][0], Panel)
    assert "Audit Summary" in str(calls[0][0][0].renderable)
    assert "Passed :" in str(calls[1][0][0])
    assert "Failed :" in str(calls[2][0][0])
    assert "Skipped:" in str(calls[3][0][0])
    assert "Score  : 80.5%" in str(calls[4][0][0])
