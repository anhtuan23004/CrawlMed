"""Factory for creating Browser and CrawlerRun configurations for Crawl4AI."""

from typing import Optional

from crawl4ai import BrowserConfig, CacheMode, CrawlerRunConfig

from ..config.settings import settings


def get_browser_config(
    headless: bool = True,
    custom_user_agent: bool = True,
) -> BrowserConfig:
    """Return standard Anti-bot browser configuration.

    Args:
        headless: Run browser in headless mode (True) or show UI (False).
        custom_user_agent: Whether to attach Chrome User-Agent spoofing.
    """
    headers = {}
    if custom_user_agent:
        headers["User-Agent"] = settings.USER_AGENT_CHROME

    return BrowserConfig(
        headless=headless,
        verbose=False,
        headers=headers if headers else None,
    )


def get_crawler_run_config(
    stream: bool = True,
    check_robots: bool = True,
    cache_mode: CacheMode = CacheMode.ENABLED,
    js_code: Optional[str] = None,
    wait_for: Optional[str] = None,
) -> CrawlerRunConfig:
    """Return configuration for a crawl session.

    Args:
        stream: Enable streaming mode (process each URL immediately when done).
        check_robots: Check robots.txt before crawling.
        cache_mode: Cache mode (ENABLED / BYPASS / DISABLED).
        js_code: JavaScript code to run on page (e.g: scroll page for LazyLoad).
        wait_for: CSS selector or wait time before extraction.
    """
    kwargs = {
        "stream": stream,
        "check_robots_txt": check_robots,
        "cache_mode": cache_mode,
    }

    # Only pass if has value — avoid CrawlerRunConfig receiving None and causing silent errors
    if js_code is not None:
        kwargs["js_code"] = js_code
    if wait_for is not None:
        kwargs["wait_for"] = wait_for

    return CrawlerRunConfig(**kwargs)
