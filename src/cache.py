"""
BirdX - URL Cache Module.

Provides file-based caching for enriched URL data with TTL support.
"""

import json
import os
import time
from pathlib import Path

# Cache TTL: 1 day in seconds
CACHE_TTL_SECONDS = 86400


class CacheManager:
    """Manages URL cache with JSON file storage and TTL expiration."""

    def __init__(self, cache_file: str):
        """Initialize cache manager with file path.

        Args:
            cache_file: Path to the JSON cache file.
        """
        self.cache_file = cache_file
        self._cache: dict = {}

    def load(self) -> dict:
        """Load cache from JSON file.

        Returns:
            Dictionary of cached URL data.
        """
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, "r", encoding="utf-8") as f:
                    self._cache = json.load(f)
            except (json.JSONDecodeError, IOError) as exc:
                print(f"[cache] Warning: Failed to load cache file: {exc}")
                self._cache = {}
        else:
            self._cache = {}
        return self._cache

    def save(self) -> None:
        """Save cache to JSON file. Creates parent directory if needed."""
        # Ensure output directory exists
        Path(self.cache_file).parent.mkdir(parents=True, exist_ok=True)

        with open(self.cache_file, "w", encoding="utf-8") as f:
            json.dump(self._cache, f, indent=2, ensure_ascii=False)
        print(f"[cache] Saved {len(self._cache)} entries to {self.cache_file}")

    def get(self, url: str) -> dict | None:
        """Get cached data for a single URL.

        Args:
            url: The URL to look up.

        Returns:
            Cached data dict or None if not in cache.
        """
        entry = self._cache.get(url)
        if entry is None:
            return None
        return entry.get("data")

    def set(self, url: str, data: dict) -> None:
        """Store enriched data for a URL with current timestamp.

        Args:
            url: The URL being cached.
            data: Enriched data dict (title, content, summary, viral_score, etc.)
        """
        self._cache[url] = {"data": data, "cached_at": time.time()}

    def _is_valid_entry(self, entry: dict, max_age_seconds: int) -> bool:
        """Check if a cache entry is still valid (not expired).

        Args:
            entry: Cache entry dict with 'cached_at' timestamp.
            max_age_seconds: Maximum age in seconds before expiration.

        Returns:
            True if entry exists and is within TTL, False otherwise.
        """
        if entry is None:
            return False
        cached_at = entry.get("cached_at")
        if cached_at is None:
            return False
        age = time.time() - cached_at
        return age <= max_age_seconds

    def get_valid(
        self, urls: list[str], max_age_seconds: int = CACHE_TTL_SECONDS
    ) -> dict:
        """Get cached data for URLs that are still within TTL.

        Args:
            urls: List of URLs to check.
            max_age_seconds: Maximum age in seconds (default: 1 day).

        Returns:
            Dictionary mapping URL -> cached data for valid entries only.
        """
        valid_cache = {}
        for url in urls:
            entry = self._cache.get(url)
            if self._is_valid_entry(entry, max_age_seconds):
                valid_cache[url] = entry.get("data")
        return valid_cache


if __name__ == "__main__":
    # Quick test
    import tempfile

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        test_file = f.name

    try:
        cache = CacheManager(test_file)

        # Test set and get
        test_data = {"title": "Test", "content": "Content", "viral_score": 8}
        cache.set("https://example.com", test_data)

        retrieved = cache.get("https://example.com")
        print("Retrieved:", retrieved)
        assert retrieved == test_data, "Cache set/get failed"

        # Test valid check
        valid = cache.get_valid(["https://example.com"], CACHE_TTL_SECONDS)
        print("Valid cache:", valid)
        assert "https://example.com" in valid, "get_valid failed"

        # Test expired check
        expired = cache.get_valid(["https://example.com"], 0)
        print("Expired cache:", expired)
        assert "https://example.com" not in expired, "Expired check failed"

        print("All tests passed!")
    finally:
        os.unlink(test_file)
