"""
BirdX - AI-powered web scraper for viral trend detection.

Scraping logic using Crawl4AI's AsyncWebCrawler.
"""

import asyncio
from datetime import datetime, timezone

from crawl4ai import AsyncWebCrawler


async def scrape_urls(urls: list) -> list[dict]:
    """Scrapes a list of URLs and returns raw content as a list of dicts."""
    results = []
    async with AsyncWebCrawler() as crawler:
        for url in urls:
            try:
                result = await crawler.arun(url=url)
                results.append(
                    {
                        "url": url,
                        "title": (result.metadata or {}).get("title", ""),
                        "content": result.markdown or result.cleaned_html or "",
                        "scraped_at": datetime.now(timezone.utc).isoformat(),
                    }
                )
            except Exception as exc:
                print(f"[scraper] Failed to scrape {url}: {exc}")
    return results


if __name__ == "__main__":
    sample_urls = ["https://www.reddit.com/r/technology"]
    data = asyncio.run(scrape_urls(sample_urls))
    print(data)
