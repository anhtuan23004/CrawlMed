"""Factory tạo cấu hình Browser và CrawlerRun cho Crawl4AI."""

from typing import Optional

from crawl4ai import BrowserConfig, CacheMode, CrawlerRunConfig

from ..config.settings import settings


def get_browser_config(
    headless: bool = True,
    custom_user_agent: bool = True,
) -> BrowserConfig:
    """Trả về cấu hình trình duyệt chuẩn Anti-bot.

    Args:
        headless: Chạy ẩn trình duyệt (True) hay hiện giao diện (False).
        custom_user_agent: Có gắn User-Agent giả lập Chrome hay không.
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
    """Trả về cấu hình cho một phiên crawl.

    Args:
        stream: Bật streaming mode (xử lý từng URL ngay khi xong).
        check_robots: Kiểm tra robots.txt trước khi crawl.
        cache_mode: Chế độ cache (ENABLED / BYPASS / DISABLED).
        js_code: Đoạn Javascript chạy trên trang (vd: cuộn trang LazyLoad).
        wait_for: CSS selector hoặc thời gian chờ trước khi trích xuất.
    """
    kwargs = {
        "stream": stream,
        "check_robots_txt": check_robots,
        "cache_mode": cache_mode,
    }

    # Chỉ truyền khi có giá trị — tránh CrawlerRunConfig nhận None rồi lỗi ngầm
    if js_code is not None:
        kwargs["js_code"] = js_code
    if wait_for is not None:
        kwargs["wait_for"] = wait_for

    return CrawlerRunConfig(**kwargs)
