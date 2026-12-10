from typing import Literal

from pydantic import Field

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class Settings(BaseSettings):
    app_name: str = "Agent Task API"

    app_env: Literal[
        "development",
        "testing",
        "production"
    ] = "development"

    debug: bool = False

    max_page_size: int = Field(
        default=100,
        ge=10,
        le=1000
    )

    max_retry_count: int = Field(
        default=3,
        ge=0,
        le=3
    )

    log_level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR"
    ] = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    


settings = Settings()