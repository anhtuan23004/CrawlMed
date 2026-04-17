"""Service for discovering links from a specific page (without sitemap)."""

from typing import List, Optional
from urllib.parse import urlparse, urljoin
from crawl4ai import AsyncWebCrawler
from ..core.crawler_engine import get_browser_config, get_crawler_run_config
from ..utils.logger import logger


class DiscoveryService:
    """Discover internal links from a starting URL."""

    def __init__(self):
        self.browser_config = get_browser_config()
        # Single page fetch doesn't need stream
        self.run_config = get_crawler_run_config(stream=False)

    async def discover_links(
        self,
        url: str,
        filter_keywords: Optional[List[str]] = None,
    ) -> List[str]:
        """Crawl a page and extract all valid internal links."""
        logger.info(f"Discovering links from: {url}")

        parsed_source = urlparse(url)
        base_domain = parsed_source.netloc

        discovered_urls = set()

        async with AsyncWebCrawler(config=self.browser_config) as crawler:
            result = await crawler.arun(url=url, config=self.run_config)

            if not result.success:
                logger.error(f"Cannot crawl discovery page: {result.error_message}")
                return []

            # Get list of links from crawl result
            # Note: crawl4ai v0.8.x returns links in result.links
            all_links = result.links.get("internal", [])

            for link in all_links:
                href = link.get("href", "")
                if not href:
                    continue

                # Convert relative links to absolute
                full_url = urljoin(url, href)
                parsed_link = urlparse(full_url)

                # Only keep links from same domain
                if parsed_link.netloc != base_domain:
                    continue

                # Remove anchor links (#) or unnecessary query strings (optional)
                clean_url = full_url.split('#')[0].split('?')[0].rstrip('/')

                # Apply filter if provided
                if filter_keywords:
                    if any(kw.lower() in clean_url.lower() for kw in filter_keywords):
                        discovered_urls.add(clean_url)
                else:
                    discovered_urls.add(clean_url)

        logger.info(f"Found {len(discovered_urls)} potential links from {url}")
        return list(discovered_urls)
