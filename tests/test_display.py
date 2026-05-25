from core.display import print_header, print_item, print_summary

def test_print_header(capsys):
    print_header("1.2.3")
    captured = capsys.readouterr()
    assert "Security Audit Toolkit v1.2.3" in captured.out

def test_print_item(capsys):
    item = {"id": "A1", "title": "Test Control", "risk": "CRITICAL", "description": "Test Desc"}
    print_item(1, item)
    captured = capsys.readouterr()
    assert "[1] A1 - Test Control" in captured.out
    assert "Risk: CRITICAL" in captured.out
    assert "Test Desc" in captured.out

def test_print_item_defaults(capsys):
    item = {"id": "A2", "title": "Test Control 2"}
    print_item(2, item)
    captured = capsys.readouterr()
    assert "Risk: MEDIUM" in captured.out

def test_print_summary(capsys):
    print_summary(10, 5, 2, 75.5)
    captured = capsys.readouterr()
    assert "Audit Summary" in captured.out
    assert "Passed :" in captured.out
    assert "10" in captured.out
    assert "Failed :" in captured.out
    assert "5" in captured.out
    assert "Skipped:" in captured.out
    assert "2" in captured.out
    assert "Score  : 75.5%" in captured.out
