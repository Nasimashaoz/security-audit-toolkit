import pytest
import json
from pathlib import Path

FRAMEWORKS_DIR = Path(__file__).parent.parent / "frameworks"

def test_frameworks_schema():
    framework_files = list(FRAMEWORKS_DIR.glob("*.json"))
    assert len(framework_files) > 0, "No framework files found"

    for fw_file in framework_files:
        with open(fw_file) as f:
            data = json.load(f)

        assert "framework" in data, f"Missing 'framework' key in {fw_file.name}"
        assert "items" in data, f"Missing 'items' key in {fw_file.name}"
        assert isinstance(data["items"], list), f"'items' should be a list in {fw_file.name}"

        for i, item in enumerate(data["items"]):
            assert "id" in item, f"Missing 'id' in item {i} of {fw_file.name}"
            assert "title" in item, f"Missing 'title' in item {i} of {fw_file.name}"
            assert "risk" in item, f"Missing 'risk' in item {i} of {fw_file.name}"
            assert item["risk"] in ["CRITICAL", "HIGH", "MEDIUM", "LOW"], f"Invalid risk level in item {i} of {fw_file.name}"
