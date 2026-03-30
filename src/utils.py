"""
BirdX - AI-powered web scraper for viral trend detection.

Utility / helper functions.
"""

import json
import re
from datetime import datetime, timezone


def slugify(text: str) -> str:
    """Convert text to a URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text


def timestamp_filename(prefix: str = "results", ext: str = "csv") -> str:
    """Return a timestamped filename like results_20240101_120000.csv."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}.{ext}"


def chunk_list(lst: list, size: int) -> list[list]:
    """Split a list into chunks of the given size."""
    return [lst[i : i + size] for i in range(0, len(lst), size)]


def pretty_print_json(data: dict | list) -> None:
    """Pretty-print a dict or list as JSON to stdout."""
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))
