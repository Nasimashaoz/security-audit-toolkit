from core.display import print_header, print_item, print_summary, console
from unittest.mock import MagicMock

def test_print_header(monkeypatch):
    mock_print = MagicMock()
    monkeypatch.setattr(console, "print", mock_print)
    print_header("1.0.0")
    assert mock_print.called

def test_print_item(monkeypatch):
    mock_print = MagicMock()
    monkeypatch.setattr(console, "print", mock_print)

    # Test with default risk
    print_item(1, {"id": "1", "title": "Test", "description": "Desc"})
    assert mock_print.call_count == 3

    mock_print.reset_mock()
    # Test with custom risk
    print_item(2, {"id": "2", "title": "Test2", "risk": "CRITICAL"})
    assert mock_print.call_count == 3

    mock_print.reset_mock()
    # Test with missing description
    print_item(3, {"id": "3", "title": "Test3"})
    assert mock_print.call_count == 3

def test_print_summary(monkeypatch):
    mock_print = MagicMock()
    monkeypatch.setattr(console, "print", mock_print)
    print_summary(10, 2, 1, 80.5)
    assert mock_print.call_count == 5
