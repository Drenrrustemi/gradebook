"""Persistence layer — load and save gradebook data as JSON."""

import json
import logging
import os

logger = logging.getLogger(__name__)

DEFAULT_PATH = "data/gradebook.json"

_EMPTY: dict = {"students": [], "courses": [], "enrollments": []}


def _empty_data() -> dict:
    """Return a fresh empty gradebook structure."""
    return {"students": [], "courses": [], "enrollments": []}


def load_data(path: str = DEFAULT_PATH) -> dict:
    """Load gradebook data from a JSON file.

    Args:
        path: Path to the JSON file.

    Returns:
        dict: Gradebook data with keys 'students', 'courses', 'enrollments'.
              Returns an empty structure on missing or unreadable file.
    """
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        logger.info("Data loaded from '%s'.", path)
        # Ensure all expected keys exist (forward-compat guard)
        for key in ("students", "courses", "enrollments"):
            data.setdefault(key, [])
        return data
    except FileNotFoundError:
        logger.info("'%s' not found — starting with empty data.", path)
        return _empty_data()
    except json.JSONDecodeError as exc:
        logger.error("JSONDecodeError reading '%s': %s", path, exc)
        print(
            f"⚠️  Warning: '{path}' contains invalid JSON ({exc}).\n"
            "   The file may be corrupted. Starting with empty data."
        )
        return _empty_data()


def save_data(data: dict, path: str = DEFAULT_PATH) -> None:
    """Persist gradebook data to a JSON file.

    Args:
        data: Gradebook data dict to serialise.
        path: Destination file path (parent directories created if absent).
    """
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
        logger.info("Data saved to '%s'.", path)
    except OSError as exc:
        logger.error("Failed to save data to '%s': %s", path, exc)
        print(f"❌ Error saving data: {exc}")
