"""Central CLI coordinator for Crawl4AI Production."""

import asyncio
import argparse
import sys
from urllib.parse import urlparse

from src.config.settings import settings
from src.services.crawler_service import CrawlerService
from src.services.sitemap_service import SitemapService
from src.services.discovery_service import DiscoveryService
from src.utils.file_io import load_json, save_json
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

    # If auto-detect is enabled or URL doesn't end with .xml
    sitemap_url = args.url
    sitemap_service = SitemapService()

    if args.auto_detect or not sitemap_url.lower().endswith('.xml'):
        detected = sitemap_service.discover_sitemap(sitemap_url)
        if detected:
            sitemap_url = detected
        else:
            if args.auto_detect:
                logger.error(f"Cannot auto-detect sitemap for {args.url}. Please provide direct .xml URL.")
                return

    # Generate default filename from domain if user doesn't pass --output
    out_file = args.output
    if not out_file:
        domain = urlparse(sitemap_url).netloc.replace(".", "_")
        out_file = f"{settings.OUTPUT_DIR}/sitemap_{domain}.json"
        
    urls = sitemap_service.extract_and_save(
        sitemap_url=sitemap_url,
        output_file=out_file,
        filter_keywords=filters,
        exclude_keywords=excludes,
    )

    if urls:
        logger.info(
            f"Completed! {len(urls)} URLs saved to {out_file}\n"
            f"  → Next: python -m src.main crawl --input {out_file}"
        )
    else:
        logger.warning("No URLs found after filtering.")


async def handle_crawl(args: argparse.Namespace) -> None:
    """Handle crawl command: read JSON or URL → crawl streaming → save markdown."""
    logger.info("--- STARTING: STREAMING CRAWLER ---")

    urls = []

    # Case 1: Direct URL input (Discovery Mode)
    if args.url:
        discovery_service = DiscoveryService()
        # If there are filter keywords from old sitemap command, we can reuse filter logic here
        # For simple CLI, default to get all links or allow user to input filter later
        urls = await discovery_service.discover_links(args.url)
        if not urls:
            logger.warning(f"No links found to crawl from {args.url}")
            return

    # Case 2: JSON file input
    elif args.input:
        data = load_json(args.input)
        if not data:
            logger.error(f"File {args.input} is empty or does not exist.")
            return

        # Validate: ensure data is list of strings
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

    crawler_service = CrawlerService()
    results = await crawler_service.crawl_urls(urls, output_dir=args.output_dir)
    
    success_count = sum(1 for r in results if r["success"])
    logger.info(f"=== COMPLETED: {success_count}/{len(results)} URLs successful ===")


def build_parser() -> argparse.ArgumentParser:
    """Build CLI parser — separate for easier testing."""
    parser = argparse.ArgumentParser(
        description="Crawl4AI Production CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Usage examples:\n"
            "  python -m src.main sitemap --url https://example.com/sitemap.xml --filter thuoc\n"
            "  python -m src.main crawl --input output/sitemap.json --output-dir output/data/"
        ),
    )
    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
        help="System commands",
    )

    # 1. Sitemap Command
    sp = subparsers.add_parser("sitemap", help="Extract URLs from Sitemap XML")
    sp.add_argument(
        "--url", required=True,
        help="URL to website or sitemap file (e.g: https://domain/sitemap.xml)",
    )
    sp.add_argument(
        "--auto-detect", action="store_true",
        help="Auto-detect sitemap from domain",
    )
    sp.add_argument(
        "--filter", default="",
        help="Keywords to KEEP, comma-separated (e.g: thuoc,drugs)",
    )
    sp.add_argument(
        "--exclude", default="",
        help="Keywords to EXCLUDE, comma-separated (e.g: author,tag)",
    )
    sp.add_argument(
        "--output", default="",
        help="Output JSON file path (default: auto-generated from domain)",
    )

    # 2. Crawl Command
    cp = subparsers.add_parser("crawl", help="Batch crawl URLs (Streaming)")
    group = cp.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--input",
        help="JSON file containing list of URLs",
    )
    group.add_argument(
        "--url",
        help="Starting page URL to auto-discover links and crawl",
    )
    cp.add_argument(
        "--output-dir", default=settings.OUTPUT_DIR,
        help=f"Directory to save Markdown files (default: {settings.OUTPUT_DIR}/)",
    )

    return parser


def main() -> None:
    """Main CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "sitemap":
            asyncio.run(handle_sitemap(args))
        elif args.command == "crawl":
            asyncio.run(handle_crawl(args))
    except KeyboardInterrupt:
        logger.info("\n⚠️ User cancelled (Ctrl+C).")
        sys.exit(130)
    except Exception as exc:
        logger.error(f"Critical error: {exc}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
