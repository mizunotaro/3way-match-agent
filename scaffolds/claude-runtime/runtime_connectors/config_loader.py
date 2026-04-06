"""Runtime configuration loader with YAML and environment variable support."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


class FreeeRuntimeConfig(BaseSettings):
    base_url: str = Field(default="https://api.freee.co.jp")
    access_token: str = Field(default="")
    company_id: str = Field(default="")
    export_dir: Path = Field(default=Path("./workspace/input/freee_exports"))


class KintoneRuntimeConfig(BaseSettings):
    base_url: str = Field(default="https://example.cybozu.com")
    app_id: str = Field(default="")
    api_token: str = Field(default="")
    export_dir: Path = Field(default=Path("./workspace/input/kintone_exports"))


class MatchingRulesRuntimeConfig(BaseSettings):
    primary_keys: list[str] = Field(default_factory=lambda: ["purchase_request_no", "reference_number"])
    secondary_keys: list[str] = Field(default_factory=lambda: ["vendor_name", "total_amount", "document_date"])
    amount_tolerance: float = Field(default=1.0)
    date_tolerance_days: int = Field(default=7)


class OutputPathsConfig(BaseSettings):
    match_result_dir: Path = Field(default=Path("./workspace/output/match_results"))
    review_queue_dir: Path = Field(default=Path("./workspace/output/review_queue"))
    report_dir: Path = Field(default=Path("./workspace/output/reports"))
    log_dir: Path = Field(default=Path("./workspace/logs"))


class RuntimeConfig(BaseSettings):
    freee: FreeeRuntimeConfig = Field(default_factory=FreeeRuntimeConfig)
    kintone: KintoneRuntimeConfig = Field(default_factory=KintoneRuntimeConfig)
    matching_rules: MatchingRulesRuntimeConfig = Field(default_factory=MatchingRulesRuntimeConfig)
    output_paths: OutputPathsConfig = Field(default_factory=OutputPathsConfig)
    evidence_dir: Path = Field(default=Path("./workspace/input/evidence"))
    timezone: str = Field(default="Asia/Tokyo")
    read_only_mode: bool = Field(default=True)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="RUNTIME_",
        env_nested_delimiter="__",
        extra="ignore",
    )


def load_yaml_config(config_dir: Path) -> dict[str, Any]:
    yaml_files = ["data_sources.yaml", "output_paths.yaml", "matching_rules.yaml"]
    config_data: dict[str, Any] = {}
    for yaml_file in yaml_files:
        yaml_path = config_dir / yaml_file
        if yaml_path.exists():
            try:
                with open(yaml_path, encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if data:
                        config_data.update(data)
                logger.info(f"Loaded config from {yaml_path}")
            except yaml.YAMLError as exc:
                logger.error(f"Failed to load {yaml_path}: {exc}")
    return config_data


def load_runtime_config(config_dir: Path | None = None) -> RuntimeConfig:
    if config_dir is None:
        config_dir = Path.cwd() / "config"
    yaml_config = load_yaml_config(config_dir)
    runtime_config = RuntimeConfig()
    if yaml_config.get("sources"):
        sources = yaml_config["sources"]
        if sources.get("evidence_dir"):
            runtime_config.evidence_dir = Path(sources["evidence_dir"])
        if sources.get("freee_export_dir"):
            runtime_config.freee.export_dir = Path(sources["freee_export_dir"])
        if sources.get("kintone_export_dir"):
            runtime_config.kintone.export_dir = Path(sources["kintone_export_dir"])
    if yaml_config.get("paths"):
        paths = yaml_config["paths"]
        if paths.get("match_result_dir"):
            runtime_config.output_paths.match_result_dir = Path(paths["match_result_dir"])
        if paths.get("review_queue_dir"):
            runtime_config.output_paths.review_queue_dir = Path(paths["review_queue_dir"])
        if paths.get("report_dir"):
            runtime_config.output_paths.report_dir = Path(paths["report_dir"])
        if paths.get("log_dir"):
            runtime_config.output_paths.log_dir = Path(paths["log_dir"])
    if yaml_config.get("header_level"):
        header = yaml_config["header_level"]
        if header.get("primary_keys"):
            runtime_config.matching_rules.primary_keys = header["primary_keys"]
        if header.get("secondary_keys"):
            runtime_config.matching_rules.secondary_keys = header["secondary_keys"]
        if header.get("amount_tolerance") is not None:
            runtime_config.matching_rules.amount_tolerance = float(header["amount_tolerance"])
        if header.get("date_tolerance_days") is not None:
            runtime_config.matching_rules.date_tolerance_days = int(header["date_tolerance_days"])
    logger.info("Runtime configuration loaded successfully")
    return runtime_config
