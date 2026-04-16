import logging
import sys
from pathlib import Path


def setup_logger(
    name: str,
    level: int = logging.INFO,
    log_to_file: bool = True,
) -> logging.Logger:
    """Setup and return a logger instance.

    Args:
        name: Logger name (usually module name).
        level: Minimum log level (default INFO).
        log_to_file: Whether to log to file.

    Returns:
        Configured logging.Logger instance.
    """
    logger = logging.getLogger(name)

    # Only add handler if not exists to avoid duplicate logs
    if logger.handlers:
        return logger

    logger.setLevel(level)

    # Log format: Time - Logger Name - Level - Message
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler (replaces print)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler — only create when requested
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
            # Don't crash app just because can't create log directory
            logger.warning(f"Cannot create log file: {exc}")

    # Prevent log propagation to root logger causing duplicates
    logger.propagate = False

    return logger


# Default logger instance for app
logger = setup_logger("crawl4ai")
