from unittest.mock import patch, MagicMock
from core.display import print_header, print_item, print_summary

@patch("core.display.console")
def test_print_header(mock_console):
    print_header("1.2.3")
    mock_console.print.assert_called_once()
    panel = mock_console.print.call_args[0][0]
    assert "1.2.3" in str(panel.renderable)

@patch("core.display.console")
def test_print_item(mock_console):
    item = {"id": "A01", "title": "Test Control", "risk": "CRITICAL", "description": "desc"}
    print_item(1, item)
    assert mock_console.print.call_count == 3

    # Test fallback risk color
    mock_console.reset_mock()
    item_no_risk = {"id": "A02", "title": "No Risk Control"}
    print_item(2, item_no_risk)
    assert mock_console.print.call_count == 3

@patch("core.display.console")
def test_print_summary(mock_console):
    print_summary(10, 2, 3, 85.5)
    assert mock_console.print.call_count == 5
    # The first call is Panel, the rest are strings
    assert "Passed" in mock_console.print.call_args_list[1][0][0]
    assert "Failed" in mock_console.print.call_args_list[2][0][0]
    assert "Skipped" in mock_console.print.call_args_list[3][0][0]
    assert "85.5%" in mock_console.print.call_args_list[4][0][0]
