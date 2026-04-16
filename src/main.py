"""CLI điều phối trung tâm cho Crawl4AI Production."""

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
    """Chuyển chuỗi 'a,b,c' thành list, trả None nếu rỗng."""
    if not raw or not raw.strip():
        return None
    return [kw.strip() for kw in raw.split(",") if kw.strip()]


async def handle_sitemap(args: argparse.Namespace) -> None:
    """Xử lý lệnh sitemap: tải → lọc → lưu JSON."""
    logger.info("--- BẮT ĐẦU: SITEMAP EXTRACTOR ---")

    filters = _parse_keywords(args.filter)
    excludes = _parse_keywords(args.exclude)

    # Nếu bật auto-detect hoặc URL không phải kết thúc bằng .xml
    sitemap_url = args.url
    sitemap_service = SitemapService()
    
    if args.auto_detect or not sitemap_url.lower().endswith('.xml'):
        detected = sitemap_service.discover_sitemap(sitemap_url)
        if detected:
            sitemap_url = detected
        else:
            if args.auto_detect:
                logger.error(f"Không thể tự động tìm thấy sitemap cho {args.url}. Vui lòng truyền URL .xml trực tiếp.")
                return

    # Sinh tên file mặc định từ domain nếu user không truyền --output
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
            f"Hoàn thành! {len(urls)} URLs đã lưu vào {out_file}\n"
            f"  → Tiếp theo: python -m src.main crawl --input {out_file}"
        )
    else:
        logger.warning("Không tìm thấy URL nào sau khi lọc.")


async def handle_crawl(args: argparse.Namespace) -> None:
    """Xử lý lệnh crawl: đọc JSON hoặc URL → crawl streaming → lưu markdown."""
    logger.info("--- BẮT ĐẦU: STREAMING CRAWLER ---")
    
    urls = []
    
    # Trường hợp 1: Truyền trực tiếp URL (Discovery Mode)
    if args.url:
        discovery_service = DiscoveryService()
        # Nếu có từ khoá filter trong sitemap command cũ, ta có thể tái sử dụng logic filter ở đây
        # Ở CLI đơn giản, ta mặc định lấy toàn bộ link hoặc cho phép user input filter sau này
        urls = await discovery_service.discover_links(args.url)
        if not urls:
            logger.warning(f"Không tìm thấy link nào để crawl từ {args.url}")
            return
    
    # Trường hợp 2: Truyền file JSON
    elif args.input:
        data = load_json(args.input)
        if not data:
            logger.error(f"File {args.input} trống hoặc không tồn tại.")
            return
            
        # Validate: đảm bảo data là list of strings
        if not isinstance(data, list):
            logger.error(f"File {args.input} không phải danh sách URLs.")
            return
            
        urls = [item for item in data if isinstance(item, str)]
        if not urls:
            logger.error(f"Không tìm thấy URL hợp lệ trong {args.input}.")
            return
            
        if len(urls) < len(data):
            logger.warning(f"Bỏ qua {len(data) - len(urls)} mục không phải URL.")
    
    else:
        logger.error("Bạn phải truyền --url hoặc --input để bắt đầu crawl.")
        return

    crawler_service = CrawlerService()
    results = await crawler_service.crawl_urls(urls, output_dir=args.output_dir)
    
    success_count = sum(1 for r in results if r["success"])
    logger.info(f"=== HOÀN TẤT: {success_count}/{len(results)} URLs thành công ===")


def build_parser() -> argparse.ArgumentParser:
    """Xây dựng CLI parser — tách riêng để dễ test."""
    parser = argparse.ArgumentParser(
        description="Crawl4AI Production CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Ví dụ sử dụng:\n"
            "  python -m src.main sitemap --url https://example.com/sitemap.xml --filter thuoc\n"
            "  python -m src.main crawl --input output/sitemap.json --output-dir output/data/"
        ),
    )
    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
        help="Các lệnh hệ thống",
    )

    # 1. Sitemap Command
    sp = subparsers.add_parser("sitemap", help="Trích xuất URLs từ Sitemap XML")
    sp.add_argument(
        "--url", required=True,
        help="URL tới website hoặc file sitemap (vd: https://domain/sitemap.xml)",
    )
    sp.add_argument(
        "--auto-detect", action="store_true",
        help="Tự động tìm kiếm sitemap từ domain",
    )
    sp.add_argument(
        "--filter", default="",
        help="Từ khoá GIỮ LẠI, phân cách bằng dấu phẩy (vd: thuoc,drugs)",
    )
    sp.add_argument(
        "--exclude", default="",
        help="Từ khoá LOẠI BỎ, phân cách bằng dấu phẩy (vd: author,tag)",
    )
    sp.add_argument(
        "--output", default="",
        help="Đường dẫn file JSON kết quả (mặc định: tự sinh từ domain)",
    )

    # 2. Crawl Command
    cp = subparsers.add_parser("crawl", help="Crawl hàng loạt URLs (Streaming)")
    group = cp.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--input",
        help="File JSON chứa danh sách URLs",
    )
    group.add_argument(
        "--url",
        help="URL trang web khởi đầu để tự động khám phá link và crawl",
    )
    cp.add_argument(
        "--output-dir", default=settings.OUTPUT_DIR,
        help=f"Thư mục lưu file Markdown (mặc định: {settings.OUTPUT_DIR}/)",
    )

    return parser


def main() -> None:
    """Entrypoint chính của CLI."""
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "sitemap":
            asyncio.run(handle_sitemap(args))
        elif args.command == "crawl":
            asyncio.run(handle_crawl(args))
    except KeyboardInterrupt:
        logger.info("\n⚠️ Người dùng đã huỷ (Ctrl+C).")
        sys.exit(130)
    except Exception as exc:
        logger.error(f"Lỗi nghiêm trọng: {exc}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
