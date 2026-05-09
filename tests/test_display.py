import pytest
from core.display import print_header, print_item, print_summary, console
from unittest.mock import patch, MagicMock

def test_print_header():
    with patch.object(console, 'print') as mock_print:
        print_header("1.0.0")
        mock_print.assert_called_once()
        args, _ = mock_print.call_args
        assert "1.0.0" in str(args[0].renderable)

def test_print_item():
    item = {"id": "1", "title": "Test Title", "risk": "CRITICAL", "description": "Test Desc"}
    with patch.object(console, 'print') as mock_print:
        print_item(1, item)
        assert mock_print.call_count == 3
        # First print should be title
        assert "Test Title" in str(mock_print.call_args_list[0][0][0])
        # Second print should be risk
        assert "CRITICAL" in str(mock_print.call_args_list[1][0][0])
        assert "red" in str(mock_print.call_args_list[1][0][0])
        # Third print should be desc
        assert "Test Desc" in str(mock_print.call_args_list[2][0][0])

def test_print_item_default_risk():
    item = {"id": "1", "title": "Test Title"} # No risk or description
    with patch.object(console, 'print') as mock_print:
        print_item(1, item)
        assert mock_print.call_count == 3
        assert "MEDIUM" in str(mock_print.call_args_list[1][0][0])

def test_print_summary():
    with patch.object(console, 'print') as mock_print:
        print_summary(10, 2, 1, 95.5)
        assert mock_print.call_count == 5
        assert "10" in str(mock_print.call_args_list[1][0][0])
        assert "2" in str(mock_print.call_args_list[2][0][0])
        assert "1" in str(mock_print.call_args_list[3][0][0])
        assert "95.5" in str(mock_print.call_args_list[4][0][0])
