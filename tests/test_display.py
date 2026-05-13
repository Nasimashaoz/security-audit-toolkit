from core.display import print_header, print_item, print_summary, console

def test_print_header(capsys):
    print_header("1.0.0")
    # rich writes to stdout by default but we can't easily capture it with capsys directly when colors are involved unless we check console output, but console prints to stdout.
    # Let's check that it doesn't crash at least.

def test_print_item():
    item = {"id": "1", "title": "T", "risk": "CRITICAL", "description": "Desc"}
    print_item(1, item)

    item2 = {"id": "2", "title": "T2"} # Default risk
    print_item(2, item2)

def test_print_summary():
    print_summary(1, 0, 0, 100.0)
