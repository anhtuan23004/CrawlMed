"""Service crawl hàng loạt URL bằng Async Streaming."""

import hashlib
from pathlib import Path
from typing import Any, Dict, List, Optional

from crawl4ai import AsyncWebCrawler
from crawl4ai import MemoryAdaptiveDispatcher, RateLimiter

from ..config.settings import settings
from ..core.crawler_engine import get_browser_config, get_crawler_run_config
from ..utils.file_io import save_markdown
from ..utils.logger import logger


def _safe_filename(url: str, max_len: int = 80) -> str:
    """Generate safe filename from URL.

    If name is too long, truncate and add short hash to avoid duplicates.
    """
    name = url.replace("://", "_").replace("/", "_").replace("?", "_").replace("&", "_")

    if len(name) <= max_len:
        return name

    # Truncate + add 8-char hash to ensure uniqueness
    url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
    return f"{name[:max_len]}_{url_hash}"


class CrawlerService:
    """Manage batch URL crawling workflow with Streaming Mode."""

    def __init__(
        self,
        semaphore_count: Optional[int] = None,
        stream: bool = True,
        check_robots: bool = True,
    ):
        count = semaphore_count or settings.DEFAULT_SEMAPHORE_COUNT

        self.browser_config = get_browser_config()
        self.run_config = get_crawler_run_config(
            stream=stream,
            check_robots=check_robots,
        )

        self.dispatcher = MemoryAdaptiveDispatcher(
            memory_threshold_percent=settings.MEMORY_THRESHOLD_PERCENT,
            check_interval=1.0,
            max_session_permit=count,
            rate_limiter=RateLimiter(
                base_delay=(
                    settings.RATE_LIMIT_BASE_DELAY_MIN,
                    settings.RATE_LIMIT_BASE_DELAY_MAX,
                ),
                max_delay=settings.RATE_LIMIT_MAX_DELAY,
            ),
        )
        self._semaphore_count = count

    async def crawl_urls(
        self,
        urls: List[str],
        output_dir: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Batch crawl URLs using Async Streaming.

        Args:
            urls: List of URLs to crawl.
            output_dir: Directory to save Markdown files (None = don't save).

        Returns:
            List of dicts containing results for each URL.
        """
        if not urls:
            logger.warning("No URLs to crawl.")
            return []

        # Remove duplicate URLs (preserve order)
        unique_urls = list(dict.fromkeys(urls))
        if len(unique_urls) < len(urls):
            logger.info(f"Removed {len(urls) - len(unique_urls)} duplicate URLs.")

        logger.info(
            f"Starting crawl of {len(unique_urls)} URLs "
            f"(max_permit={self._semaphore_count}, stream=True)"
        )

        # Create output dir before crawling
        if output_dir:
            Path(output_dir).mkdir(parents=True, exist_ok=True)

        results: List[Dict[str, Any]] = []

        async with AsyncWebCrawler(config=self.browser_config) as crawler:
            async for result in await crawler.arun_many(
                unique_urls,
                config=self.run_config,
                dispatcher=self.dispatcher,
            ):
                if result.success:
                    content = (
                        result.markdown.raw_markdown
                        if result.markdown
                        else ""
                    )
                    logger.info(f"✅ {result.url} [{len(content)} chars]")

                    if output_dir and content:
                        filename = _safe_filename(result.url)
                        filepath = str(Path(output_dir) / f"{filename}.md")
                        save_markdown(content, filepath)

                    results.append({"url": result.url, "success": True})
                else:
                    error_msg = result.error_message or "Unknown error"

                    if result.status_code == 403 and "robots.txt" in error_msg:
                        logger.warning(f"🚫 {result.url} — Blocked by robots.txt")
                    else:
                        logger.error(f"❌ {result.url} — {error_msg}")

                    results.append({
                        "url": result.url,
                        "success": False,
                        "error": error_msg,
                    })

        logger.info(
            f"Completed: {sum(1 for r in results if r['success'])}/{len(results)} successful."
        )
        return results
