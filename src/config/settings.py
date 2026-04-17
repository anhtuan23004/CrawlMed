"""Configuration settings for the crawler application."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Keys
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None

    # Crawler Settings
    DEFAULT_SEMAPHORE_COUNT: int = 5
    MIN_SEMAPHORE_COUNT: int = 1
    MAX_SEMAPHORE_COUNT: int = 10
    MEMORY_THRESHOLD_PERCENT: float = 80.0
    RATE_LIMIT_BASE_DELAY_MIN: float = 1.0
    RATE_LIMIT_BASE_DELAY_MAX: float = 2.0
    RATE_LIMIT_MAX_DELAY: float = 10.0

    # Adaptive Rate Limiting
    ADAPTIVE_RATE_LIMITING: bool = False
    CONCURRENCY_SCALE_UP_THRESHOLD: int = 10
    CONCURRENCY_SCALE_DOWN_THRESHOLD: int = 3
    CONCURRENCY_ADJUSTMENT_STEP: int = 2

    # Timeout (seconds)
    REQUEST_TIMEOUT: int = 30

    # Common User-Agents
    USER_AGENT_CHROME: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    )

    # Paths
    OUTPUT_DIR: str = "output"
    PROMPTS_DIR: str = "src/prompts"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
