import logging
import sys
from pathlib import Path


def setup_logger(
    name: str,
    level: int = logging.INFO,
    log_to_file: bool = True,
) -> logging.Logger:
    """Thiết lập và trả về một instance logger.

    Args:
        name: Tên logger (thường là tên module).
        level: Mức log tối thiểu (mặc định INFO).
        log_to_file: Có ghi log ra file hay không.

    Returns:
        logging.Logger đã được cấu hình.
    """
    logger = logging.getLogger(name)

    # Chỉ add handler nếu chưa có để tránh duplicate log
    if logger.handlers:
        return logger

    logger.setLevel(level)

    # Định dạng log: Thời gian - Tên Logger - Cấp độ - Thông báo
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Handler ghi ra màn hình console (thay cho print)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler — chỉ tạo khi được yêu cầu
    if log_to_file:
        try:
            log_dir = Path("logs")
            log_dir.mkdir(exist_ok=True)
            file_handler = logging.FileHandler(
                log_dir / "crawler.log",
                encoding="utf-8",
            )
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except OSError as exc:
            # Không crash app chỉ vì không tạo được thư mục log
            logger.warning(f"Không thể tạo file log: {exc}")

    # Ngăn log lan truyền lên root logger gây duplicate
    logger.propagate = False

    return logger


# Default logger instance cho app
logger = setup_logger("crawl4ai")
