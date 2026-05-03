import pytest
from core.display import print_header, print_item, print_summary

def test_print_header(capsys):
    print_header("1.0.0")
    captured = capsys.readouterr()
    assert "Security Audit Toolkit v1.0.0" in captured.out

def test_print_item(capsys):
    item = {"id": "A01", "title": "Test Title", "risk": "CRITICAL", "description": "Test Description"}
    print_item(1, item)
    captured = capsys.readouterr()
    assert "[1] A01 - Test Title" in captured.out
    assert "Risk: CRITICAL" in captured.out
    assert "Test Description" in captured.out

def test_print_item_default_risk(capsys):
    item = {"id": "A01", "title": "Test Title"}
    print_item(1, item)
    captured = capsys.readouterr()
    assert "[1] A01 - Test Title" in captured.out
    assert "Risk: MEDIUM" in captured.out

def test_print_summary(capsys):
    print_summary(passed=10, failed=2, skipped=1, score=85.5)
    captured = capsys.readouterr()
    assert "Audit Summary" in captured.out
    assert "Passed : 10" in captured.out
    assert "Failed : 2" in captured.out
    assert "Skipped: 1" in captured.out
    assert "Score  : 85.5%" in captured.out
