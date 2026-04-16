import json
from pathlib import Path
from typing import Any, Dict, List, Union

from .logger import logger


def save_json(
    data: Union[List, Dict, Any],
    filepath: Union[str, Path],
) -> bool:
    """Save data to JSON file safely.

    Args:
        data: Data to save (list, dict, ...).
        filepath: Path to destination file.

    Returns:
        True if save successful, False if error.
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Write to temp file first, then rename — avoid empty file if crash mid-process
        tmp_path = path.with_suffix(".tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        tmp_path.replace(path)

        logger.info(f"Saved {len(data) if isinstance(data, (list, dict)) else 1} items to {path}")
        return True
    except (OSError, TypeError, ValueError) as exc:
        logger.error(f"Error saving JSON file {filepath}: {exc}")
        return False


def load_json(filepath: Union[str, Path]) -> Union[List, Dict, Any]:
    """Read data from JSON file.

    Args:
        filepath: Path to JSON file.

    Returns:
        Parsed data, or empty list if error.
    """
    try:
        path = Path(filepath)
        if not path.exists():
            logger.warning(f"File does not exist: {filepath}")
            return []
        if path.stat().st_size == 0:
            logger.warning(f"File is empty: {filepath}")
            return []
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as exc:
        logger.error(f"JSON file syntax error {filepath}: {exc}")
        return []
    except OSError as exc:
        logger.error(f"Error reading file {filepath}: {exc}")
        return []


def save_markdown(content: str, filepath: Union[str, Path]) -> bool:
    """Save Text/Markdown to file.

    Args:
        content: Content to save.
        filepath: Path to destination file.

    Returns:
        True if save successful, False if error.
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.debug(f"Saved markdown: {path.name}")
        return True
    except OSError as exc:
        logger.error(f"Error saving markdown {filepath}: {exc}")
        return False
