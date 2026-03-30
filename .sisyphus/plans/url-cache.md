# URL Caching Feature Implementation

## TL;DR

> **Quick Summary**: Add URL-level caching to BirdX that stores full enriched data (scraped content + LLM analysis) in a JSON file. URLs cached within 1 day skip the entire pipeline and use cached data directly.

> **Deliverables**:
> - `src/cache.py` — Cache module with TTL support
> - Updated `main.py` — Cache check before pipeline, cache update after enrichment
> - `outputs/cache.json` — Cache storage file (auto-created)

> **Estimated Effort**: Short
> **Parallel Execution**: NO - sequential (small task)
> **Critical Path**: Create cache module → Integrate in main.py → Test

---

## Context

### Original Request
User wants to implement URL caching where:
- If URLs are already cached (within 1 day), skip all processing
- If URLs are not cached (or cache expired), process normally and cache results

### Requirements Confirmed
- **Cache Scope**: Full enriched data (scraped content + LLM analysis)
- **Storage**: File-based JSON (`outputs/cache.json`)
- **Pipeline Flow**: Skip entire pipeline for cached URLs
- **Cache TTL**: 1 day (86400 seconds)

---

## Work Objectives

### Core Objective
Implement URL caching so repeated runs skip already-processed URLs, reducing API calls and execution time.

### Concrete Deliverables
1. `src/cache.py` — Cache module with:
   - `load_cache()` — Load cache from JSON file
   - `save_cache()` — Save cache to JSON file  
   - `get_cached_data(urls, max_age_seconds)` — Return cached data for URLs within TTL
   - `set_cached_data(url, data)` — Store enriched data for a URL
   - `is_valid(cached_entry, max_age_seconds)` — Check if cache entry is still valid

2. `main.py` — Modified to:
   - Check cache before running pipeline
   - Separate URLs into cached vs needs-processing
   - Only process uncached URLs
   - Merge cached + new data for export

### Definition of Done
- [ ] `src/cache.py` exists with all cache functions
- [ ] `python main.py` runs without errors
- [ ] Second run uses cached data (verify with print statements)
- [ ] Cache file is created in `outputs/cache.json`

### Must Have
- Cache TTL of exactly 1 day (86400 seconds)
- Cache stores: url, title, content, summary, viral_score, category, scraped_at

### Must NOT Have
- Don't cache to database (user wants JSON)
- Don't modify analyzer.py or scraper.py logic
- Don't cache partial data (only complete enriched records)

---

## Verification Strategy

### Test Decision
- **Infrastructure exists**: YES (Python, no test framework)
- **Automated tests**: NO (simple feature, manual verification)
- **Framework**: N/A

### QA Policy
Manual verification via print statements and cache file inspection.

---

## Execution Strategy

### Task Breakdown

```
Task 1: Create src/cache.py
├── Implement cache data structures
├── Implement load_cache() / save_cache()
├── Implement is_valid() TTL checker
├── Implement get_cached_data() - returns dict of cached URLs within TTL
└── Implement set_cached_data() - adds entry to cache

Task 2: Integrate cache in main.py
├── Import cache module
├── Check cache before pipeline - separate URLs into cached/uncached
├── Process only uncached URLs through pipeline  
├── Merge cached + new data for export
└── Update cache after enrichment completes

Task 3: Manual verification
├── Run python main.py - first run should process all URLs
├── Run python main.py - second run should use cache
└── Verify outputs/cache.json exists and contains data
```

### Dependency
- Task 1 → Task 2 (can't integrate without module)
- Task 2 → Task 3 (need integration to verify)

---

## TODOs

- [ ] 1. Create `src/cache.py` with cache module

  **What to do**:
  - Create `src/cache.py` file
  - Define `CacheManager` class with:
    - `__init__(cache_file)` — Set cache file path
    - `load()` — Load JSON from file, return {} if not exists
    - `save()` — Save cache dict to JSON file
    - `get_valid(urls, max_age_seconds)` — Filter URLs that have valid (non-expired) cache
    - `get(url)` — Get cached data for single URL
    - `set(url, data)` — Store enriched data with timestamp
    - `_is_valid_entry(entry, max_age_seconds)` — Check if entry TTL is valid
  - Use `time.time()` for timestamps, calculate age in seconds
  - TTL constant: `CACHE_TTL_SECONDS = 86400` (1 day)

  **Must NOT do**:
  - Don't use external caching libraries (keep it simple)
  - Don't add unnecessary features (eviction, etc.)

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Simple file I/O and dict operations, no complex logic
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: Task 2
  - **Blocked By**: None

  **References**:
  - `src/scraper.py` — Understand data structure being cached
  - `config/settings.py` — Cache file path configuration

  **Acceptance Criteria**:
  - [ ] File created: src/cache.py
  - [ ] All 5 methods implemented
  - [ ] CACHE_TTL_SECONDS = 86400 defined
  - [ ] CacheManager can load/save JSON file
  - [ ] TTL validation works correctly

  **QA Scenarios**:

  Scenario: Cache stores and retrieves data correctly
    Tool: Bash
    Preconditions: No cache file exists
    Steps:
      1. Run: `cd /Users/aaliev/Dev/Personal/BirdX && python -c "
from src.cache import CacheManager
import time

cache = CacheManager('outputs/test_cache.json')
cache.set('https://example.com', {'title': 'Test', 'content': 'Content', 'scraped_at': time.time()})
loaded = cache.get('https://example.com')
print('RETRIEVED:', loaded)
"`
    Expected Result: Output shows retrieved data with title 'Test'
    Evidence: Terminal output

  Scenario: TTL validation rejects expired cache
    Tool: Bash
    Preconditions: Cache file with old entry exists
    Steps:
      1. Run: `cd /Users/aaliev/Dev/Personal/BirdX && python -c "
from src.cache import CacheManager

cache = CacheManager('outputs/test_cache.json')
# Manually create expired entry (age > 86400 seconds)
cache._cache['https://old.com'] = {'data': 'old', 'cached_at': time.time() - 100000}
cache.save()

# Check if valid
valid = cache.get_valid(['https://old.com'], 86400)
print('VALID:', valid)
"`
    Expected Result: Output shows empty dict (expired entry not returned)
    Evidence: Terminal output

  **Commit**: NO

---

- [ ] 2. Integrate cache in `main.py`

  **What to do**:
  - Import `CacheManager` from `src.cache`
  - Add config: `CACHE_FILE = os.path.join(OUTPUT_DIR, "cache.json")`
  - At start of `main()`:
    - Create cache manager: `cache = CacheManager(CACHE_FILE)`
    - Load cache: `cache.load()`
    - Check which URLs are cached: `cached_urls = cache.get_valid(TARGET_URLS, CACHE_TTL_SECONDS)`
    - Determine uncached: `uncached_urls = [u for u in TARGET_URLS if u not in cached_urls]`
    - Print cache stats: `print(f"[cache] {len(cached_urls)} cached, {len(uncached_urls)} need processing")`
  - If all URLs cached:
    - Load full cached data: `enriched_data = [cache.get(u) for u in TARGET_URLS]`
    - Skip entire pipeline, go directly to export
  - If some URLs need processing:
    - Process only `uncached_urls` through pipeline
    - After `analyze_trends()` completes:
      - For each new result, store in cache: `cache.set(result['url'], result)`
    - Merge: `enriched_data = list(cached_urls.values()) + new_enriched_data`
  - After successful export, save cache: `cache.save()`

  **Must NOT do**:
  - Don't modify analyzer.py or scraper.py
  - Don't break existing functionality if no URLs need processing

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Integration work, follows existing patterns
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: Task 3
  - **Blocked By**: Task 1

  **References**:
  - `main.py:43-85` — Existing main() function to modify
  - `src/cache.py` — Cache module to integrate (from Task 1)

  **Acceptance Criteria**:
  - [ ] Cache imported in main.py
  - [ ] URLs checked against cache before processing
  - [ ] Cached URLs skip scraping + analysis
  - [ ] New results stored in cache after analysis
  - [ ] Cache persists to outputs/cache.json

  **QA Scenarios**:

  Scenario: First run processes all URLs and creates cache
    Tool: Bash
    Preconditions: No cache file, have TARGET_URLS in .env
    Steps:
      1. Run: `cd /Users/aaliev/Dev/Personal/BirdX && python main.py 2>&1 | head -20`
    Expected Result: Shows processing URLs, creates outputs/cache.json
    Evidence: Terminal output + cache file exists

  Scenario: Second run uses cached data
    Tool: Bash
    Preconditions: Cache file exists with valid entries
    Steps:
      1. Run: `cd /Users/aaliev/Dev/Personal/BirdX && python main.py 2>&1 | grep -i cache`
    Expected Result: Shows "X cached, 0 need processing"
    Evidence: Terminal output

  **Commit**: NO

---

- [ ] 3. Verify full integration works

  **What to do**:
  - Run `python main.py` and verify:
    - First run processes all URLs
    - Cache file created in outputs/cache.json
  - Run `python main.py` again
    - Should show cached URLs being used
    - Should complete faster
  - Check cache.json content is valid JSON with expected fields

  **Must NOT do**:
  - Don't modify anything if it works

  **Recommended Agent Profile**:
  - **Category**: `unspecified-low`
    - Reason: Verification task
  - **Skills**: None required

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential
  - **Blocks**: None
  - **Blocked By**: Task 2

  **References**:
  - `outputs/cache.json` — Verify cache structure

  **Acceptance Criteria**:
  - [ ] First run: All URLs processed, cache created
  - [ ] Second run: Shows cached URLs, faster execution
  - [ ] Cache.json has valid structure with all enriched fields

  **QA Scenarios**:

  Scenario: Full pipeline with cache - first run
    Tool: Bash
    Preconditions: Clean state
    Steps:
      1. Run: `cd /Users/aaliev/Dev/Personal/BirdX && rm -f outputs/cache.json && python main.py --no-sheets 2>&1`
    Expected Result: Processes URLs, creates cache, exports CSV
    Evidence: Terminal output + files created

  Scenario: Full pipeline with cache - second run
    Tool: Bash
    Preconditions: Cache exists from first run
    Steps:
      1. Run: `cd /Users/aaliev/Dev/Personal/BirdX && python main.py --no-sheets 2>&1`
    Expected Result: Shows cached URLs, skips processing, uses cached data
    Evidence: Terminal output shows cache hits

  **Commit**: NO

---

## Final Verification Wave

> After implementation, user will manually verify by running main.py twice.

- [ ] F1. Manual verification — Run main.py twice
  Output: Cache working correctly (second run faster, uses cache)

---

## Success Criteria

### Verification Commands
```bash
# First run - should process all URLs
python main.py --no-sheets

# Second run - should use cache
python main.py --no-sheets | grep -i cache

# Check cache file
cat outputs/cache.json | python -m json.tool
```

### Final Checklist
- [ ] src/cache.py created with all functions
- [ ] main.py integrated with cache check
- [ ] First run creates cache file
- [ ] Second run uses cached data
- [ ] Cache TTL is exactly 1 day (86400 seconds)
