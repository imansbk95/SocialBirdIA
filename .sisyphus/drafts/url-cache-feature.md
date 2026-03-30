# Draft: URL Caching Feature

## Requirements (confirmed)
- **Cache Scope**: Full enriched data (scraped content + LLM analysis results)
- **Storage**: File-based JSON (`outputs/cache.json`)
- **Pipeline Flow**: Skip entire pipeline for cached URLs (use cached enriched data directly)
- **Cache TTL**: 1 day (24 hours)

## Technical Decisions
- Need to track: URL, title, content, summary, viral_score, category, scraped_at
- Cache structure: `{ url: { data, cached_at } }`
- Need cache validation/check function in main.py before running pipeline
- Need cache update function after enrichment completes

## Open Questions
- [x] What to cache? → Full enriched data
- [x] Where to store? → File-based JSON
- [x] How to handle in pipeline? → Skip entire pipeline for cached URLs

## Scope Boundaries
- INCLUDE: Cache module, integration with main.py, cache file management
- EXCLUDE: Google Sheets cache, modifications to analyzer/scraper logic
