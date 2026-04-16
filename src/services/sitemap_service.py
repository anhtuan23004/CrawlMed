import requests
import xml.etree.ElementTree as ET
import re
from typing import List, Optional
from urllib.parse import urlparse, urljoin

import requests
from requests.exceptions import ConnectionError, HTTPError, Timeout

from ..config.settings import settings
from ..utils.file_io import save_json
from ..utils.logger import logger


class SitemapService:
    """Quản lý toàn bộ quy trình tải và phân tách sitemap XML."""

    def __init__(self, timeout: int = None):
        self.headers = {"User-Agent": settings.USER_AGENT_CHROME}
        self.timeout = timeout or settings.REQUEST_TIMEOUT

    def discover_sitemap(self, base_url: str) -> Optional[str]:
        """Tự động tìm kiếm sitemap từ domain hoặc base URL.
        
        Thứ tự ưu tiên: robots.txt -> /sitemap.xml -> /sitemap_index.xml
        """
        parsed = urlparse(base_url)
        root_url = f"{parsed.scheme}://{parsed.netloc}"
        
        # 1. Kiểm tra robots.txt
        robots_url = urljoin(root_url, "/robots.txt")
        logger.info(f"Đang kiểm tra robots.txt tại: {robots_url}")
        try:
            response = requests.get(robots_url, headers=self.headers, timeout=self.timeout)
            if response.status_code == 200:
                sitemaps = re.findall(r"^Sitemap:\s*(.+)$", response.text, re.MULTILINE | re.IGNORECASE)
                if sitemaps:
                    found = sitemaps[0].strip()
                    logger.info(f"Tìm thấy sitemap trong robots.txt: {found}")
                    return found
        except Exception as e:
            logger.warning(f"Không thể đọc robots.txt: {e}")

        # 2. Thử các đường dẫn phổ biến
        common_paths = ["/sitemap.xml", "/sitemap_index.xml", "/sitemap_products.xml"]
        for path in common_paths:
            test_url = urljoin(root_url, path)
            logger.info(f"Thử đường dẫn sitemap phổ biến: {test_url}")
            try:
                response = requests.get(test_url, headers=self.headers, timeout=self.timeout, stream=True)
                if response.status_code == 200 and "xml" in response.headers.get("Content-Type", "").lower():
                    logger.info(f"Tìm thấy sitemap tại: {test_url}")
                    return test_url
            except Exception:
                continue
                
        logger.warning(f"Không tự động tìm thấy sitemap cho {base_url}")
        return None

    def fetch_sitemap(self, sitemap_url: str) -> Optional[bytes]:
        """Tải nội dung XML từ sitemap URL.

        Returns:
            bytes nội dung XML, hoặc None nếu lỗi.
        """
        logger.info(f"Đang tải sitemap từ: {sitemap_url}")
        try:
            response = requests.get(
                sitemap_url,
                headers=self.headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.content
        except Timeout:
            logger.error(f"Timeout khi tải sitemap (>{self.timeout}s): {sitemap_url}")
            return None
        except ConnectionError:
            logger.error(f"Không thể kết nối đến: {sitemap_url}")
            return None
        except HTTPError as exc:
            logger.error(f"HTTP {exc.response.status_code} khi tải: {sitemap_url}")
            return None
        except Exception as exc:
            logger.error(f"Lỗi không mong đợi khi tải sitemap: {exc}")
            return None

    def parse_sitemap(
        self,
        xml_content: bytes,
        filter_keywords: Optional[List[str]] = None,
        exclude_keywords: Optional[List[str]] = None,
    ) -> List[str]:
        """Phân tách nội dung sitemap XML thành danh sách URLs.

        Args:
            xml_content: Nội dung XML dạng bytes.
            filter_keywords: Chỉ giữ URL chứa ít nhất 1 từ khoá này.
            exclude_keywords: Loại bỏ URL chứa bất kỳ từ khoá nào trong list.

        Returns:
            Danh sách URL đã lọc.
        """
        urls: List[str] = []
        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError as exc:
            logger.error(f"Lỗi cú pháp XML: {exc}")
            return []

        namespace = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}

        # Tìm tất cả thẻ <loc>, ưu tiên namespace chuẩn
        nodes = root.findall(".//ns:loc", namespace)
        if not nodes:
            nodes = root.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
        if not nodes:
            nodes = root.findall(".//loc")

        # Pre-compute lowercase keywords một lần duy nhất (tránh tính lại mỗi vòng lặp)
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

        logger.info(f"Trích xuất được {len(urls)} URLs (từ {len(nodes)} nodes tổng)")
        return urls

    def extract_and_save(
        self,
        sitemap_url: str,
        output_file: str,
        filter_keywords: Optional[List[str]] = None,
        exclude_keywords: Optional[List[str]] = None,
    ) -> List[str]:
        """Quy trình trọn gói: Tải → Phân tách → Lưu JSON.

        Returns:
            Danh sách URL đã trích xuất (list rỗng nếu lỗi).
        """
        xml_content = self.fetch_sitemap(sitemap_url)
        if not xml_content:
            return []

        urls = self.parse_sitemap(xml_content, filter_keywords, exclude_keywords)
        if urls:
            save_json(urls, output_file)

        return urls
