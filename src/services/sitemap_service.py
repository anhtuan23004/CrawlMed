import re
import xml.etree.ElementTree as ET
from typing import List, Optional
from urllib.parse import urlparse, urljoin

import requests
from requests.exceptions import ConnectionError, HTTPError, Timeout

from ..config.settings import settings
from ..utils.file_io import save_json
from ..utils.logger import logger


class SitemapService:
    """Manage entire sitemap XML fetching and parsing workflow."""

    def __init__(self, timeout: int = None):
        self.headers = {"User-Agent": settings.USER_AGENT_CHROME}
        self.timeout = timeout or settings.REQUEST_TIMEOUT

    def discover_sitemap(self, base_url: str) -> Optional[str]:
        """Auto-discover sitemap from domain or base URL.

        Priority order: robots.txt -> /sitemap.xml -> /sitemap_index.xml
        """
        parsed = urlparse(base_url)
        root_url = f"{parsed.scheme}://{parsed.netloc}"

        # 1. Check robots.txt
        robots_url = urljoin(root_url, "/robots.txt")
        logger.info(f"Checking robots.txt at: {robots_url}")
        try:
            response = requests.get(
                robots_url,
                headers=self.headers,
                timeout=self.timeout,
            )
            if response.status_code == 200:
                sitemaps = re.findall(
                    r"^Sitemap:\s*(.+)$",
                    response.text,
                    re.MULTILINE | re.IGNORECASE,
                )
                if sitemaps:
                    found = sitemaps[0].strip()
                    logger.info(f"Found sitemap in robots.txt: {found}")
                    return found
        except Exception as e:
            logger.warning(f"Cannot read robots.txt: {e}")

        # 2. Try common paths
        common_paths = ["/sitemap.xml", "/sitemap_index.xml", "/sitemap_products.xml"]
        for path in common_paths:
            test_url = urljoin(root_url, path)
            logger.info(f"Trying common sitemap path: {test_url}")
            try:
                response = requests.get(
                    test_url,
                    headers=self.headers,
                    timeout=self.timeout,
                    stream=True,
                )
                if (response.status_code == 200 and
                        "xml" in response.headers.get("Content-Type", "").lower()):
                    logger.info(f"Found sitemap at: {test_url}")
                    return test_url
            except Exception:
                continue

        logger.warning(f"Cannot auto-discover sitemap for {base_url}")
        return None

    def fetch_sitemap(self, sitemap_url: str) -> Optional[bytes]:
        """Fetch XML content from sitemap URL.

        Returns:
            XML content as bytes, or None if error.
        """
        logger.info(f"Fetching sitemap from: {sitemap_url}")
        try:
            response = requests.get(
                sitemap_url,
                headers=self.headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.content
        except Timeout:
            logger.error(f"Timeout fetching sitemap (>{self.timeout}s): {sitemap_url}")
            return None
        except ConnectionError:
            logger.error(f"Cannot connect to: {sitemap_url}")
            return None
        except HTTPError as exc:
            logger.error(f"HTTP {exc.response.status_code} fetching: {sitemap_url}")
            return None
        except Exception as exc:
            logger.error(f"Unexpected error fetching sitemap: {exc}")
            return None

    def parse_sitemap(
        self,
        xml_content: bytes,
        filter_keywords: Optional[List[str]] = None,
        exclude_keywords: Optional[List[str]] = None,
    ) -> List[str]:
        """Parse sitemap XML content into list of URLs.

        Args:
            xml_content: XML content as bytes.
            filter_keywords: Only keep URLs containing at least one of these keywords.
            exclude_keywords: Exclude URLs containing any keyword in the list.

        Returns:
            List of filtered URLs.
        """
        urls: List[str] = []
        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError as exc:
            logger.error(f"XML syntax error: {exc}")
            return []

        namespace = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}

        # Find all <loc> tags, prioritize standard namespace
        nodes = root.findall(".//ns:loc", namespace)
        if not nodes:
            nodes = root.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
        if not nodes:
            nodes = root.findall(".//loc")

        # Pre-compute lowercase keywords once (avoid recalculating each loop)
        lower_filters = [kw.lower() for kw in filter_keywords] if filter_keywords else None
        lower_excludes = [ex.lower() for ex in exclude_keywords] if exclude_keywords else None

        for loc in nodes:
            if not loc.text:
                continue

            url = loc.text.strip()
            url_lower = url.lower()

            # Positive filter
            if lower_filters and not any(kw in url_lower for kw in lower_filters):
                continue

            # Negative filter
            if lower_excludes and any(ex in url_lower for ex in lower_excludes):
                continue

            urls.append(url)

        logger.info(f"Extracted {len(urls)} URLs (from {len(nodes)} total nodes)")
        return urls

    def extract_and_save(
        self,
        sitemap_url: str,
        output_file: str,
        filter_keywords: Optional[List[str]] = None,
        exclude_keywords: Optional[List[str]] = None,
    ) -> List[str]:
        """Full workflow: Fetch → Parse → Save JSON.

        Returns:
            List of extracted URLs (empty list if error).
        """
        xml_content = self.fetch_sitemap(sitemap_url)
        if not xml_content:
            return []

        urls = self.parse_sitemap(xml_content, filter_keywords, exclude_keywords)
        if urls:
            save_json(urls, output_file)

        return urls
