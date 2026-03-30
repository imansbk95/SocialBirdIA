"""
BirdX - Supabase Database Operations.

Handles writing scrape results to Supabase.
"""

import os
from datetime import datetime
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "")

_client: Client | None = None


def get_client() -> Client:
    """Get or create Supabase client."""
    global _client
    if not _client:
        if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
            raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
        _client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
    return _client


def save_scrape_results(
    user_id: str, results: list[dict], token_usage: dict | None = None
) -> int:
    """Save scrape results to Supabase.

    Args:
        user_id: The user's UUID in Supabase
        results: List of enriched data dicts
        token_usage: Optional dict with prompt_tokens, completion_tokens, total_tokens

    Returns:
        Number of records saved
    """
    client = get_client()

    records = []
    for item in results:
        record = {
            "user_id": user_id,
            "url": item.get("url", ""),
            "title": item.get("title", ""),
            "content": item.get("content", ""),
            "summary": item.get("summary", ""),
            "viral_score": item.get("viral_score"),
            "category": item.get("category", ""),
            "status": "success",
            "scraped_at": datetime.utcnow().isoformat(),
        }
        if token_usage:
            record["prompt_tokens"] = token_usage.get("prompt_tokens", 0)
            record["completion_tokens"] = token_usage.get("completion_tokens", 0)
            record["total_tokens"] = token_usage.get("total_tokens", 0)
        records.append(record)

    if records:
        client.table("scrape_results").insert(records).execute()

    return len(records)


def get_tracked_urls(user_id: str) -> list[dict]:
    """Get tracked URLs for a user.

    Args:
        user_id: The user's UUID in Supabase

    Returns:
        List of tracked URL dicts
    """
    client = get_client()
    response = (
        client.table("tracked_urls")
        .select("*")
        .eq("user_id", user_id)
        .eq("active", True)
        .execute()
    )
    return response.data or []


def add_tracked_url(user_id: str, url: str, name: str | None = None) -> dict:
    """Add a new URL to track.

    Args:
        user_id: The user's UUID
        url: URL to track
        name: Optional friendly name

    Returns:
        Created URL record
    """
    client = get_client()
    response = (
        client.table("tracked_urls")
        .insert(
            {
                "user_id": user_id,
                "url": url,
                "name": name or url,
            }
        )
        .execute()
    )
    return response.data[0] if response.data else {}


def remove_tracked_url(url_id: str) -> bool:
    """Remove a tracked URL (soft delete).

    Args:
        url_id: The URL's UUID

    Returns:
        True if successful
    """
    client = get_client()
    client.table("tracked_urls").update({"active": False}).eq("id", url_id).execute()
    return True
