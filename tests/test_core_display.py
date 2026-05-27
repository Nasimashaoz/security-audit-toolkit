from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    console.begin_capture()
    print_header("1.2.3")
    output = console.end_capture()
    assert "Security Audit Toolkit v1.2.3" in output

def test_print_item(capsys):
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "CRITICAL",
        "description": "Test description"
    }

    console.begin_capture()
    print_item(1, item)
    output = console.end_capture()

    assert "[1] A01 - Broken Access Control" in output
    assert "Risk:" in output
    assert "CRITICAL" in output
    assert "Test description" in output

def test_print_item_default_risk(capsys):
    item = {
        "id": "A02",
        "title": "Default Risk Test",
    }

    console.begin_capture()
    print_item(2, item)
    output = console.end_capture()

    assert "[2] A02 - Default Risk Test" in output
    assert "Risk:" in output
    assert "MEDIUM" in output

def test_print_summary(capsys):
    console.begin_capture()
    print_summary(5, 2, 1, 62.5)
    output = console.end_capture()

    assert "Audit Summary" in output
    assert "Passed :" in output
    assert "5" in output
    assert "Failed :" in output
    assert "2" in output
    assert "Skipped:" in output
    assert "1" in output
    assert "Score  : 62.5%" in output
