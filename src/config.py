"""Configuration management for Limitless Journal."""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Limitless API
    limitless_api_key: SecretStr

    # Gemini API
    gemini_api_key: SecretStr
    gemini_model: str = "gemini-3-flash-preview"

    # Journal Output
    journal_output_path: Path = Path("./journals")

    # Schedule
    schedule_time: str = "06:00"
    timezone: str = "Asia/Tokyo"

    # Apple Reminders
    reminders_list_name: str = "Limitless TODO"

    # Logging
    log_level: str = "INFO"
    log_dir: Path = Path("logs/limitless-journal")


# Singleton instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get the application settings singleton."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
