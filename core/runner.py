"""
Audit runner core logic.
Handles loading checklists and tracking session results.
"""

from pathlib import Path
import json


def get_available_frameworks(frameworks_dir: Path) -> list:
    """Return a list of available framework names."""
    return [p.stem for p in frameworks_dir.glob("*.json")]


def load_checklist(frameworks_dir: Path, framework: str) -> dict:
    """Load a framework checklist from JSON."""
    path = frameworks_dir / f"{framework}.json"
    if not path.exists():
        raise FileNotFoundError(f"Framework '{framework}' not found at {path}")
    with open(path) as f:
        return json.load(f)
