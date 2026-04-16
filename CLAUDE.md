# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Crawl4AI production web crawler for extracting structured data from pharmaceutical/medicine websites. The project has two workflows:

1. **Legacy/Root scripts** (`main.py`, `scripts/*.py`) - Direct crawl4ai usage with LLM extraction
2. **Production CLI** (`src/main.py` + `src/` modules) - Clean CLI with sitemap extraction and bulk crawling

## Common Commands

### Environment Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp env.example .env
# Edit .env and add OPENAI_API_KEY
```

### Production CLI (Preferred)
```bash
# Extract URLs from sitemap with keyword filtering
python -m src.main sitemap \
  --url https://example.com/sitemap.xml \
  --filter thuoc,drugs \
  --exclude author,tag,blog

# Batch crawl URLs from JSON file
python -m src.main crawl \
  --input output/sitemap.json \
  --output-dir output/data/
```

### Legacy CLI (Root main.py)
```bash
# Crawl a single category URL
python main.py <category_url>

# Crawl multiple categories from file
python main.py --file categories.txt
```

### Scripts
```bash
# Simple crawl (no LLM extraction)
python scripts/1.simple_crawl.py

# Single URL with LLM extraction
python scripts/2.llm_extract.py

# Sitemap XML extraction (standalone)
python scripts/6.sitemap_extractor.py
```

## Architecture

### Source Structure (`src/`)

**`config/settings.py`**: Configuration via pydantic-settings
- Reads from `.env` (env_file="utf-8", extra="ignore")
- Settings: API keys (OPENAI, GEMINI), crawler params (semaphore, rate limits), timeouts, paths

**`models/schemas.py`**: Pydantic models for structured extraction
- `ResultSchema`: Basic info (title, description, url, name)
- `ProductDetailSchema`: Full product data (name, ingredient, usage, dosage, adverse_effects, careful, preservation, category, dosage_form, manufacturer, made_in, brand_origin, prescription_drug, registration_number, url)

**`core/crawler_engine.py`**: Factory functions for crawl4ai configs
- `get_browser_config(headless=True, custom_user_agent=True)`: BrowserConfig with Chrome user-agent
- `get_crawler_run_config(stream=True, check_robots=True, cache_mode, js_code, wait_for)`: CrawlerRunConfig

**`services/`**:
- `sitemap_service.py`: Fetches XML sitemaps, parses `<loc>` tags with namespace-aware parsing, filters by include/exclude keywords
- `crawler_service.py`: Batch crawling with `AsyncWebCrawler.arun_many()`, `MemoryAdaptiveDispatcher`, rate limiting

**`utils/`**:
- `logger.py`: Setup logging to console + `logs/crawler.log` (prevents duplicate handlers)
- `file_io.py`: Safe JSON/MD I/O with temp-file atomic writes (`tmp_path.replace(path)`)

### Crawl4AI Integration

The project uses crawl4ai library (`AsyncWebCrawler`) with:
- **BrowserConfig**: Headless browser with custom user-agent (anti-bot)
- **CrawlerRunConfig**: Streaming mode, robots.txt checking, cache control, optional JS execution
- **LLMExtractionStrategy**: Structured extraction using GPT-4o with JSON schema validation
- **MemoryAdaptiveDispatcher**: Concurrency control based on memory usage
- **RateLimiter**: Base delay 1-2s, max delay 10s per request

### Data Flow (Production CLI)

1. **Sitemap Command**: `SitemapService.extract_and_save()` → fetch XML → parse `<loc>` → filter keywords → save JSON
2. **Crawl Command**: Load JSON URLs → `CrawlerService.crawl_urls()` → `crawler.arun_many()` with dispatcher → stream results → save markdown files

### Key Patterns

- **Anti-bot**: Chrome user-agent via `settings.USER_AGENT_CHROME`, headless mode
- **Streaming**: Use `arun_many()` with async for to process results incrementally
- **Safe I/O**: Write to `.tmp` file then `replace()` to avoid corruption on crash
- **URL deduplication**: `list(dict.fromkeys(urls))` preserves order while removing duplicates
- **Filename safety**: `_safe_filename()` limits length, adds MD5 hash suffix for long URLs

### Sitemap Strategy

Different websites require different filter/exclude strategies (see `scripts/6.sitemap_extractor.py` comments):
- **thuocbietduoc.com.vn**: Root → filter "drugs" → child sitemaps → filter "thuoc-"
- **trungtamthuoc.com**: Root → filter "thuoc", "men-vi-sinh" → or use direct `sitemap_proX.xml`
- **trungsoncare.com/pharmart.vn**: Direct sitemap.xml with strong exclude list
- **longchau.com.vn**: Root → filter categories → child sitemaps → no filter needed
