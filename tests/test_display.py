import pytest
from unittest.mock import MagicMock
from core.display import print_header, print_item, print_summary, console

def test_print_header(mocker):
    mock_print = mocker.patch.object(console, "print")
    print_header("1.0.0")
    mock_print.assert_called_once()
    args, kwargs = mock_print.call_args
    assert "Security Audit Toolkit v1.0.0" in str(args[0].renderable)

def test_print_item(mocker):
    mock_print = mocker.patch.object(console, "print")
    item = {"id": "A01", "title": "Test Item", "risk": "HIGH", "description": "Test Desc"}
    print_item(1, item)
    assert mock_print.call_count == 3

    calls = mock_print.call_args_list
    assert "[1] A01 - Test Item" in str(calls[0][0][0])
    assert "HIGH" in str(calls[1][0][0])
    assert "Test Desc" in str(calls[2][0][0])

def test_print_summary(mocker):
    mock_print = mocker.patch.object(console, "print")
    print_summary(5, 2, 1, 62.5)
    assert mock_print.call_count == 5

    calls = mock_print.call_args_list
    assert "Audit Summary" in str(calls[0][0][0].renderable)
    assert "Passed" in str(calls[1][0][0]) and "5" in str(calls[1][0][0])
    assert "Failed" in str(calls[2][0][0]) and "2" in str(calls[2][0][0])
    assert "Skipped" in str(calls[3][0][0]) and "1" in str(calls[3][0][0])
    assert "Score" in str(calls[4][0][0]) and "62.5%" in str(calls[4][0][0])
