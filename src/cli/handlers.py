"""CLI command handlers."""

import argparse
from urllib.parse import urlparse

from src.config.settings import settings
from src.services.crawler_service import CrawlerService
from src.services.sitemap_service import SitemapService
from src.services.discovery_service import DiscoveryService
from src.utils.file_io import load_json
from src.utils.logger import logger


def _parse_keywords(raw: str) -> list[str] | None:
    """Convert 'a,b,c' string to list, return None if empty."""
    if not raw or not raw.strip():
        return None
    return [kw.strip() for kw in raw.split(",") if kw.strip()]


async def handle_sitemap(args: argparse.Namespace) -> None:
    """Handle sitemap command: fetch → filter → save JSON."""
    logger.info("--- STARTING: SITEMAP EXTRACTOR ---")

    filters = _parse_keywords(args.filter)
    excludes = _parse_keywords(args.exclude)
    sitemap_url = args.url
    sitemap_service = SitemapService()

    if args.auto_detect or not sitemap_url.lower().endswith('.xml'):
        detected = sitemap_service.discover_sitemap(sitemap_url)
        if detected:
            sitemap_url = detected
        elif args.auto_detect:
            logger.error(
                f"Cannot auto-detect sitemap for {args.url}. "
                "Please provide direct .xml URL."
            )
            return

    domain = urlparse(sitemap_url).netloc.replace('.', '_')
    out_file = args.output or f"{settings.OUTPUT_DIR}/sitemap_{domain}.json"
    urls = sitemap_service.extract_and_save(sitemap_url, out_file, filters, excludes)

    if urls:
        logger.info(
            f"Completed! {len(urls)} URLs saved to {out_file}\n"
            f"  → Next: python -m src.main crawl --input {out_file}",
        )
    else:
        logger.warning("No URLs found after filtering.")


async def handle_crawl(args: argparse.Namespace) -> None:
    """Handle crawl command: read JSON or URL → crawl streaming → save markdown."""
    logger.info("--- STARTING: STREAMING CRAWLER ---")

    if args.url:
        urls = await DiscoveryService().discover_links(args.url)
        if not urls:
            logger.warning(f"No links found to crawl from {args.url}")
            return
    elif args.input:
        data = load_json(args.input)
        if not data:
            logger.error(f"File {args.input} is empty or does not exist.")
            return
        if not isinstance(data, list):
            logger.error(f"File {args.input} is not a list of URLs.")
            return
        urls = [item for item in data if isinstance(item, str)]
        if not urls:
            logger.error(f"No valid URLs found in {args.input}.")
            return
        if len(urls) < len(data):
            logger.warning(f"Skipped {len(data) - len(urls)} non-URL items.")
    else:
        logger.error("You must provide --url or --input to start crawling.")
        return

    results = await CrawlerService().crawl_urls(urls, output_dir=args.output_dir)
    success_count = sum(1 for r in results if r['success'])
    logger.info(f"=== COMPLETED: {success_count}/{len(results)} URLs successful ===")
