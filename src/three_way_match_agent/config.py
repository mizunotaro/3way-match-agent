"""Configuration helpers with environment variable support."""

from __future__ import annotations

import logging
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


class FreeeConfig(BaseSettings):
    base_url: str = Field(default="https://api.freee.co.jp")
    access_token: str = Field(default="dummy-freee-token")
    company_id: str = Field(default="0000000")


class KintoneConfig(BaseSettings):
    base_url: str = Field(default="https://example.cybozu.com")
    app_id: str = Field(default="1")
    api_token: str = Field(default="dummy-kintone-token")


class MatchingRulesConfig(BaseSettings):
    primary_keys: list[str] = Field(default_factory=lambda: ["purchase_request_no", "reference_number"])
    secondary_keys: list[str] = Field(default_factory=lambda: ["vendor_name", "total_amount", "document_date"])
    amount_tolerance: float = Field(default=1.0)
    date_tolerance_days: int = Field(default=7)


class AppConfig(BaseSettings):
    freee: FreeeConfig = Field(default_factory=FreeeConfig)
    kintone: KintoneConfig = Field(default_factory=KintoneConfig)
    evidence_dir: Path = Field(default=Path("./data/evidence"))
    timezone: str = Field(default="Asia/Tokyo")
    matching_rules: MatchingRulesConfig = Field(default_factory=MatchingRulesConfig)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="APP_",
        env_nested_delimiter="__",
        extra="ignore",
    )


def load_config() -> AppConfig:
    """Load runtime configuration from environment variables."""
    return AppConfig()
