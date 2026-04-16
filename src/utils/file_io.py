import json
from pathlib import Path
from typing import Any, Dict, List, Union

from .logger import logger


def save_json(
    data: Union[List, Dict, Any],
    filepath: Union[str, Path],
) -> bool:
    """Lưu dữ liệu vào file JSON một cách an toàn.

    Args:
        data: Dữ liệu cần lưu (list, dict, ...).
        filepath: Đường dẫn tới file đích.

    Returns:
        True nếu lưu thành công, False nếu lỗi.
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Ghi vào file tạm trước, sau đó rename — tránh file rỗng nếu crash giữa chừng
        tmp_path = path.with_suffix(".tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        tmp_path.replace(path)

        logger.info(f"Đã lưu {len(data) if isinstance(data, (list, dict)) else 1} mục vào {path}")
        return True
    except (OSError, TypeError, ValueError) as exc:
        logger.error(f"Lỗi khi lưu file JSON {filepath}: {exc}")
        return False


def load_json(filepath: Union[str, Path]) -> Union[List, Dict, Any]:
    """Đọc dữ liệu từ file JSON.

    Args:
        filepath: Đường dẫn tới file JSON.

    Returns:
        Dữ liệu đã parse, hoặc list rỗng nếu lỗi.
    """
    try:
        path = Path(filepath)
        if not path.exists():
            logger.warning(f"File không tồn tại: {filepath}")
            return []
        if path.stat().st_size == 0:
            logger.warning(f"File rỗng: {filepath}")
            return []
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as exc:
        logger.error(f"File JSON bị lỗi cú pháp {filepath}: {exc}")
        return []
    except OSError as exc:
        logger.error(f"Lỗi khi đọc file {filepath}: {exc}")
        return []


def save_markdown(content: str, filepath: Union[str, Path]) -> bool:
    """Lưu Text/Markdown vào file.

    Args:
        content: Nội dung cần lưu.
        filepath: Đường dẫn tới file đích.

    Returns:
        True nếu lưu thành công, False nếu lỗi.
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.debug(f"Đã lưu markdown: {path.name}")
        return True
    except OSError as exc:
        logger.error(f"Lỗi khi lưu markdown {filepath}: {exc}")
        return False
