"""Service khám phá link từ một trang cụ thể (không dùng sitemap)."""

from typing import List, Optional
from urllib.parse import urlparse, urljoin
from crawl4ai import AsyncWebCrawler
from ..core.crawler_engine import get_browser_config, get_crawler_run_config
from ..utils.logger import logger

class DiscoveryService:
    """Khám phá các link nội bộ từ một URL khởi đầu."""

    def __init__(self):
        self.browser_config = get_browser_config()
        self.run_config = get_crawler_run_config(stream=False) # Lấy data page đơn nên không cần stream

    async def discover_links(self, url: str, filter_keywords: Optional[List[str]] = None) -> List[str]:
        """Crawl một trang và trích xuất tất cả các link nội bộ hợp lệ."""
        logger.info(f"Đang khám phá link từ: {url}")
        
        parsed_source = urlparse(url)
        base_domain = parsed_source.netloc
        
        discovered_urls = set()
        
        async with AsyncWebCrawler(config=self.browser_config) as crawler:
            result = await crawler.arun(url=url, config=self.run_config)
            
            if not result.success:
                logger.error(f"Không thể crawl trang discovery: {result.error_message}")
                return []
            
            # Lấy danh sách link từ kết quả crawl
            # Lưu ý: crawl4ai v0.8.x trả về link trong result.links
            all_links = result.links.get("internal", [])
            
            for link in all_links:
                href = link.get("href", "")
                if not href:
                    continue
                
                # Chuyển link tương đối thành tuyệt đối
                full_url = urljoin(url, href)
                parsed_link = urlparse(full_url)
                
                # Chỉ lấy link cùng domain
                if parsed_link.netloc != base_domain:
                    continue
                
                # Loại bỏ các link neo (#) hoặc link query không cần thiết (tuỳ chọn)
                clean_url = full_url.split('#')[0].split('?')[0].rstrip('/')
                
                # Áp dụng filter nếu có
                if filter_keywords:
                    if any(kw.lower() in clean_url.lower() for kw in filter_keywords):
                        discovered_urls.add(clean_url)
                else:
                    discovered_urls.add(clean_url)
        
        logger.info(f"Đã tìm thấy {len(discovered_urls)} link tiềm năng từ {url}")
        return list(discovered_urls)
