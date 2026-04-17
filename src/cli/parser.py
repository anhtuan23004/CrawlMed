"""CLI argument parser."""

import argparse

from src.config.settings import settings


def build_parser() -> argparse.ArgumentParser:
    """Build CLI parser — separate for easier testing."""
    parser = argparse.ArgumentParser(
        description="Crawl4AI Production CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Usage:\n"
            "  python -m src.main sitemap --url <url> --filter <kw>\n"
            "  python -m src.main crawl --input <file>"
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True, help="System commands")

    # Sitemap Command
    sp = subparsers.add_parser("sitemap", help="Extract URLs from Sitemap XML")
    sp.add_argument("--url", required=True, help="URL to sitemap or website")
    sp.add_argument("--auto-detect", action="store_true", help="Auto-detect sitemap")
    sp.add_argument("--filter", default="", help="Keywords to KEEP (comma-separated)")
    sp.add_argument("--exclude", default="", help="Keywords to EXCLUDE (comma-separated)")
    sp.add_argument("--output", default="", help="Output JSON file path")

    # Crawl Command
    cp = subparsers.add_parser("crawl", help="Batch crawl URLs (Streaming)")
    group = cp.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", help="JSON file containing list of URLs")
    group.add_argument("--url", help="Starting page URL to discover and crawl")
    cp.add_argument(
        "--output-dir",
        default=settings.OUTPUT_DIR,
        help="Directory to save Markdown files",
    )

    return parser
