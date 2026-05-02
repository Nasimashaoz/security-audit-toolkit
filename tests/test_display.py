from unittest.mock import patch
from core.display import print_header, print_item, print_summary

@patch("core.display.console.print")
def test_print_header(mock_print):
    print_header("1.0.0")
    mock_print.assert_called_once()
    panel = mock_print.call_args[0][0]
    assert "1.0.0" in str(panel.renderable)

@patch("core.display.console.print")
def test_print_item_with_description(mock_print):
    item = {"id": "A01", "title": "Test Title", "risk": "CRITICAL", "description": "Test Desc"}
    print_item(1, item)

    assert mock_print.call_count == 3
    # Check that ID, Title, Risk, Color and Desc were printed
    assert "A01" in mock_print.call_args_list[0][0][0]
    assert "Test Title" in mock_print.call_args_list[0][0][0]
    assert "CRITICAL" in mock_print.call_args_list[1][0][0]
    assert "red" in mock_print.call_args_list[1][0][0]
    assert "Test Desc" in mock_print.call_args_list[2][0][0]

@patch("core.display.console.print")
def test_print_item_no_description_default_risk(mock_print):
    item = {"id": "A02", "title": "Test Title 2"}
    print_item(2, item)

    assert mock_print.call_count == 3
    # Default risk is MEDIUM
    assert "MEDIUM" in mock_print.call_args_list[1][0][0]
    assert "yellow" in mock_print.call_args_list[1][0][0]

@patch("core.display.console.print")
def test_print_summary(mock_print):
    print_summary(5, 2, 1, 62.5)

    assert mock_print.call_count == 5
    assert "Audit Summary" in str(mock_print.call_args_list[0][0][0].renderable)
    assert "5" in mock_print.call_args_list[1][0][0]
    assert "2" in mock_print.call_args_list[2][0][0]
    assert "1" in mock_print.call_args_list[3][0][0]
    assert "62.5" in mock_print.call_args_list[4][0][0]
