import pytest
from core.display import print_header, print_item, print_summary, console

def test_print_header():
    version = "1.0.0"
    with console.capture() as capture:
        print_header(version)

    output = capture.get()
    assert "Security Audit Toolkit" in output
    assert f"v{version}" in output

def test_print_item():
    index = 1
    item = {
        "id": "A01",
        "title": "Broken Access Control",
        "risk": "HIGH",
        "description": "Ensure access controls are strictly enforced."
    }

    with console.capture() as capture:
        print_item(index, item)

    output = capture.get()
    assert f"[{index}]" in output
    assert item["id"] in output
    assert item["title"] in output
    assert "Risk:" in output
    assert item["risk"] in output
    assert item["description"] in output

def test_print_item_default_risk():
    index = 2
    item = {
        "id": "A02",
        "title": "Default Risk Test"
    }

    with console.capture() as capture:
        print_item(index, item)

    output = capture.get()
    assert f"[{index}]" in output
    assert item["id"] in output
    assert item["title"] in output
    assert "Risk:" in output
    assert "MEDIUM" in output  # default risk

def test_print_summary():
    passed = 10
    failed = 2
    skipped = 1
    score = 85.5

    with console.capture() as capture:
        print_summary(passed, failed, skipped, score)

    output = capture.get()
    assert "Audit Summary" in output
    assert f"Passed : {passed}" in output
    assert f"Failed : {failed}" in output
    assert f"Skipped: {skipped}" in output
    assert f"Score  : {score}%" in output
