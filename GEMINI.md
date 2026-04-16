# Crawl4AI Production Project Overview

This project is a production-ready web crawling and structured data extraction system built on top of the `crawl4ai` library. it is designed for high-performance, asynchronous crawling with robust error handling, rate limiting, and sitemap-based discovery.

## Key Technologies

- **[Crawl4AI](https://github.com/unclecode/crawl4ai):** Core asynchronous web crawling engine.
- **Asyncio:** Powering concurrent crawling and streaming.
- **Pydantic & Pydantic-Settings:** Configuration management and data validation.
- **OpenAI/LLMs:** Used for intelligent structured data extraction (GPT-4o/Gemini).
- **Requests:** For sitemap fetching and initial discovery.
- **Python 3.13+:** Utilizing modern async/await and type hinting.

## Project Structure

### Core Application (`src/`)
- `src/main.py`: Central CLI coordinator for the production pipeline.
- `src/core/`:
    - `crawler_engine.py`: Factory for `BrowserConfig` and `CrawlerRunConfig` (anti-bot headers, JS execution, etc.).
- `src/services/`:
    - `sitemap_service.py`: Synchronous service to fetch, parse, and filter URLs from XML sitemaps.
    - `crawler_service.py`: Asynchronous service managing `AsyncWebCrawler` with `MemoryAdaptiveDispatcher` and `RateLimiter`.
- `src/config/`:
    - `settings.py`: Pydantic-based settings loaded from `.env`.
- `src/models/`:
    - `schemas.py`: Pydantic models for structured data extraction (e.g., `ResultSchema`).
- `src/prompts/`:
    - `extraction_prompt.txt`: Instructions for LLM-based data transformation.
    - `product_detail_prompt.txt`: Specific instructions for product detail pages.

### Legacy/Experimental Scripts (`scripts/`)
- `1.simple_crawl.py`: Basic fetch example.
- `2.llm_extract.py`: Standalone LLM extraction script.
- `3.multi_url_crawler.py`: Concurrent crawler for pre-defined JSON lists.
- `4.crawl_with_profile.py`: Authenticated crawling using browser profiles.
- `5.update_profile.py`: CLI tool for browser profile management.
- `6.sitemap_extractor.py`: Legacy standalone sitemap tool.

### Other Directories
- `output/`: Results stored as Markdown, JSON, or structured data.
- `logs/`: Application logs (e.g., `crawler.log`).

## Building and Running

### Prerequisites
- Python 3.13+
- OpenAI API Key (configured in `.env`)
- Playwright browsers (installed via `crawl4ai-setup` or `playwright install`)

### Setup
1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Environment Configuration:**
   Copy `env.example` to `.env` and configure your API keys.

### Running the Production Pipeline
The project uses a structured CLI under `src.main`.

1. **Extract URLs from Sitemap:**
   ```bash
   python -m src.main sitemap --url https://example.com/sitemap.xml --filter "category-name"
   ```
2. **Crawl Extracted URLs (Streaming to Markdown):**
   ```bash
   python -m src.main crawl --input output/sitemap_example_com.json --output-dir output/data/
   ```

## Development Conventions

- **Asynchronous First:** All crawling operations must use `AsyncWebCrawler` and `asyncio`.
- **Streaming Mode:** Prefer streaming results to disk immediately to minimize memory footprint.
- **Schema-Driven:** Define extraction targets in `src/models/schemas.py` and map them to prompts in `src/prompts/`.
- **Config-Driven:** Never hardcode paths or keys; use `src/config/settings.py` and `.env`.
- **Error Handling:** Use `CrawlResult.success` and log failures to `logs/crawler.log`.
- **Anti-Bot:** Use `BrowserConfig` with custom User-Agents and appropriate delays to avoid detection.
