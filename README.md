# Crawl4AI - Production Web Crawler

A production-ready web crawler for extracting structured data from pharmaceutical/medicine websites. Built with Crawl4AI, featuring sitemap extraction, intelligent link discovery, and bulk crawling with streaming support.

## Features

- **Sitemap Extraction**: Parse XML sitemaps with intelligent filtering (include/exclude keywords)
- **Auto-Discovery**: Automatically find sitemaps via robots.txt or common paths
- **Bulk Crawling**: High-performance async crawling with streaming mode
- **Memory Management**: Adaptive dispatcher that adjusts concurrency based on memory usage
- **Rate Limiting**: Built-in rate limiter to respect server resources
- **Anti-Bot**: Chrome user-agent spoofing and headless browser mode
- **Safe I/O**: Atomic file operations with temp-file patterns
- **Link Discovery**: Discover internal links from any starting page

## Installation

### Using uv (Recommended - Faster)

```bash
# Install uv (one-time setup)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create project and install dependencies
uv sync

# Copy environment template
cp env.example .env
```

### Using pip (Alternative)

```bash
# Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp env.example .env
```

Edit `.env` and add your API keys:

```env
OPENAI_API_KEY=sk-proj-...
GEMINI_API_KEY=...
```

## Usage

### Production CLI (Recommended)

#### 1. Extract URLs from Sitemap

Extract and filter URLs from a sitemap XML:

```bash
# Basic extraction
python -m src.main sitemap --url https://example.com/sitemap.xml

# With keyword filtering (keep URLs containing these keywords)
python -m src.main sitemap \
  --url https://example.com/sitemap.xml \
  --filter thuoc,drugs,products

# With exclusion (remove URLs containing these keywords)
python -m src.main sitemap \
  --url https://example.com/sitemap.xml \
  --filter thuoc,drugs \
  --exclude author,tag,blog,comment

# Auto-detect sitemap URL
python -m src.main sitemap \
  --url https://example.com \
  --auto-detect \
  --filter drugs

# Custom output file
python -m src.main sitemap \
  --url https://example.com/sitemap.xml \
  --output output/urls.json
```

#### 2. Crawl URLs in Bulk

Crawl URLs from a JSON file or discover them automatically:

```bash
# Crawl from sitemap JSON output
python -m src.main crawl \
  --input output/sitemap.json \
  --output-dir output/data/

# Auto-discover and crawl from a starting URL
python -m src.main crawl \
  --url https://example.com/products \
  --output-dir output/data/
```

### Configuration

Environment variables in `.env`:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for LLM extraction | - |
| `GEMINI_API_KEY` | Google Gemini API key | - |
| `DEFAULT_SEMAPHORE_COUNT` | Max concurrent requests | 5 |
| `MEMORY_THRESHOLD_PERCENT` | Memory threshold for adaptive concurrency | 80.0 |
| `RATE_LIMIT_BASE_DELAY_MIN` | Min delay between requests (seconds) | 1.0 |
| `RATE_LIMIT_BASE_DELAY_MAX` | Max delay between requests (seconds) | 2.0 |
| `RATE_LIMIT_MAX_DELAY` | Maximum allowed delay (seconds) | 10.0 |
| `REQUEST_TIMEOUT` | Request timeout (seconds) | 30 |

## Project Structure

```
crawl4ai/
├── src/
│   ├── config/
│   │   └── settings.py          # Pydantic settings with .env support
│   ├── core/
│   │   └── crawler_engine.py    # Factory functions for crawl4ai configs
│   ├── models/
│   │   └── schemas.py          # Pydantic models for structured data
│   ├── services/
│   │   ├── sitemap_service.py   # Sitemap XML parsing & extraction
│   │   ├── crawler_service.py    # Bulk async crawling with streaming
│   │   └── discovery_service.py  # Link discovery from pages
│   ├── utils/
│   │   ├── logger.py            # Logging configuration
│   │   └── file_io.py           # Safe JSON/MD I/O operations
│   └── main.py                 # CLI entry point
├── scripts/                    # Legacy scripts
├── output/                     # Crawled data output
├── logs/                       # Application logs
├── requirements.txt             # Python dependencies
├── env.example                 # Environment template
└── README.md                   # This file
```

## Architecture

### Core Components

**BrowserConfig** (`src/core/crawler_engine.py`):
- Headless browser with custom Chrome user-agent
- Anti-bot detection measures

**CrawlerRunConfig**:
- Streaming mode for incremental processing
- Robots.txt compliance checking
- Optional JS execution for dynamic content
- Configurable wait conditions

**MemoryAdaptiveDispatcher**:
- Adjusts concurrent sessions based on memory usage
- Prevents system overload

**RateLimiter**:
- Randomized delays between requests
- Respects server resources

### Data Flow

1. **Sitemap Command**: `SitemapService.extract_and_save()` → fetch XML → parse `<loc>` → filter keywords → save JSON
2. **Crawl Command**: Load JSON URLs → `CrawlerService.crawl_urls()` → `crawler.arun_many()` with dispatcher → stream results → save markdown files
3. **Discovery Mode**: `DiscoveryService.discover_links()` → crawl page → extract internal links → crawl discovered URLs

## Key Patterns

- **Anti-bot**: Chrome user-agent via `USER_AGENT_CHROME`, headless mode
- **Streaming**: Use `arun_many()` with async for to process results incrementally
- **Safe I/O**: Write to `.tmp` file then `replace()` to avoid corruption on crash
- **URL deduplication**: `list(dict.fromkeys(urls))` preserves order while removing duplicates
- **Filename safety**: `_safe_filename()` limits length, adds MD5 hash suffix for long URLs

## Sitemap Strategy Examples

Different websites require different filter/exclude strategies:

| Website | Strategy |
|---------|----------|
| **thuocbietduoc.com.vn** | Root → filter "drugs" → child sitemaps → filter "thuoc-" |
| **trungtamthuoc.com** | Root → filter "thuoc", "men-vi-sinh" |
| **trungsoncare.com** | Direct sitemap.xml with strong exclude list |
| **longchau.com.vn** | Root → filter categories → child sitemaps → no filter needed |

## Development

### Running Tests

```bash
pytest
```

### Adding New Extraction Schemas

Edit `src/models/schemas.py`:

```python
from pydantic import BaseModel, Field

class YourSchema(BaseModel):
    field_name: str = Field(description="Description")
    optional_field: Optional[str] = Field(default=None, description="Description")
```

## License

MIT License

## Credits

Built with [Crawl4AI](https://github.com/unclecode/crawl4ai)
