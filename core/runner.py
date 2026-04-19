"""
Audit runner core logic.
Handles loading checklists and tracking session results.
"""

from pathlib import Path
import json


def get_available_frameworks(frameworks_dir: Path) -> list:
    return [p.stem for p in frameworks_dir.glob("*.json")]


def load_checklist(frameworks_dir: Path, framework: str) -> dict:
    path = frameworks_dir / f"{framework}.json"
    if not path.exists():
        raise FileNotFoundError(f"Framework '{framework}' not found at {path}")
    try:
        with open(path) as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format in framework '{framework}': {e}")
