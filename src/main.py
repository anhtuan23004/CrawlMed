"""Central CLI coordinator for Crawl4AI Production."""

import asyncio
import sys

from src.cli.parser import build_parser
from src.cli.handlers import handle_sitemap, handle_crawl
from src.utils.logger import logger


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
