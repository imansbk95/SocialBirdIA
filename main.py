"""
BirdX - Entry point.

Full pipeline: scrape → analyze with LLM → export to CSV → push to Google Sheets.

Usage:
    python main.py
    python main.py --no-sheets
    python main.py --output my_results.csv
"""

import argparse
import asyncio
import os
import sys

from config.settings import GOOGLE_SHEET_ID, OUTPUT_DIR, TARGET_URLS
from src.analyzer import analyze_trends, filter_relevant
from src.cache import CacheManager, CACHE_TTL_SECONDS
from src.db import save_scrape_results
from src.exporter import push_to_sheets, save_to_csv
from src.scraper import scrape_urls
from src.utils import timestamp_filename

CACHE_FILE = os.path.join(OUTPUT_DIR, "cache.json")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="BirdX – AI-powered viral trend detector for content creators."
    )
    parser.add_argument(
        "--no-sheets",
        action="store_true",
        default=False,
        help="Skip uploading results to Google Sheets.",
    )
    parser.add_argument(
        "--output",
        metavar="FILENAME",
        default=None,
        help="Custom output CSV filename (default: outputs/results_<timestamp>.csv).",
    )
    parser.add_argument(
        "--user-id",
        metavar="USER_ID",
        default=None,
        help="Supabase user ID for dashboard sync (optional).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not TARGET_URLS:
        print(
            "[main] No TARGET_URLS configured. Please set TARGET_URLS in your .env file."
        )
        sys.exit(1)

    cache = CacheManager(CACHE_FILE)
    cache.load()
    cached_data = cache.get_valid(TARGET_URLS, CACHE_TTL_SECONDS)
    cached_urls = set(cached_data.keys())
    uncached_urls = [u for u in TARGET_URLS if u not in cached_urls]

    print(f"[cache] {len(cached_urls)} cached, {len(uncached_urls)} need processing")

    if uncached_urls:
        print(f"[main] Scraping {len(uncached_urls)} URL(s)...")
        raw_data = asyncio.run(scrape_urls(uncached_urls))

        if not raw_data:
            print("[main] No data scraped. Exiting.")
            sys.exit(1)

        print(f"[main] Filtering {len(raw_data)} page(s) for viral potential...")
        filtered_data, filter_tokens = filter_relevant(raw_data)

        if not filtered_data:
            print("[main] No relevant content after filtering. Exiting.")
            sys.exit(1)

        print(f"[main] Analyzing {len(filtered_data)} page(s) with Groq...")
        new_enriched_data, analysis_tokens = analyze_trends(filtered_data)

        total_tokens = {
            "prompt_tokens": filter_tokens["prompt_tokens"]
            + analysis_tokens["prompt_tokens"],
            "completion_tokens": filter_tokens["completion_tokens"]
            + analysis_tokens["completion_tokens"],
            "total_tokens": filter_tokens["total_tokens"]
            + analysis_tokens["total_tokens"],
        }

        for item in new_enriched_data:
            cache.set(item["url"], item)

        cache.save()
        enriched_data = list(cached_data.values()) + new_enriched_data

        if args.user_id:
            print(f"[main] Syncing {len(new_enriched_data)} result(s) to Supabase...")
            saved = save_scrape_results(args.user_id, new_enriched_data, total_tokens)
            print(
                f"[main] Saved {saved} records to Supabase. Tokens used: {total_tokens['total_tokens']}"
            )
    else:
        print("[main] All URLs cached — using cached data.")
        enriched_data = list(cached_data.values())

    output_filename = args.output
    if not output_filename:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        output_filename = os.path.join(OUTPUT_DIR, timestamp_filename("results", "csv"))

    save_to_csv(enriched_data, output_filename)

    if not args.no_sheets:
        if not GOOGLE_SHEET_ID:
            print("[main] GOOGLE_SHEET_ID not set — skipping Google Sheets upload.")
        else:
            print("[main] Pushing results to Google Sheets...")
            push_to_sheets(enriched_data, GOOGLE_SHEET_ID)

    print("[main] Done.")


if __name__ == "__main__":
    main()
