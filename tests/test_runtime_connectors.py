"""Tests for runtime_connectors modules: config_loader and result_writer."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent / "scaffolds" / "claude-runtime"))

from runtime_connectors.config_loader import (
    FreeeRuntimeConfig,
    KintoneRuntimeConfig,
    MatchingRulesRuntimeConfig,
    OutputPathsConfig,
    RuntimeConfig,
    load_runtime_config,
    load_yaml_config,
)
from runtime_connectors.result_writer import ResultWriter


class TestConfigLoader:
    """Tests for config_loader.py"""

    def test_load_runtime_config_default_values(self, tmp_path: Path) -> None:
        config: RuntimeConfig = load_runtime_config(tmp_path / "config")
        assert isinstance(config, RuntimeConfig)
        assert isinstance(config.freee, FreeeRuntimeConfig)
        assert isinstance(config.kintone, KintoneRuntimeConfig)
        assert isinstance(config.matching_rules, MatchingRulesRuntimeConfig)
        assert isinstance(config.output_paths, OutputPathsConfig)
        assert config.freee.base_url == "https://api.freee.co.jp"
        assert config.kintone.base_url == "https://example.cybozu.com"
        assert config.matching_rules.amount_tolerance == 1.0
        assert config.matching_rules.date_tolerance_days == 7
        assert config.timezone == "Asia/Tokyo"
        assert config.read_only_mode is True

    def test_load_yaml_config_no_files(self, tmp_path: Path) -> None:
        config_dir: Path = tmp_path / "config"
        config_dir.mkdir()
        result: dict[str, Any] = load_yaml_config(config_dir)
        assert result == {}

    def test_load_yaml_config_data_sources(self, tmp_path: Path) -> None:
        config_dir: Path = tmp_path / "config"
        config_dir.mkdir()
        yaml_content: dict[str, Any] = {
            "sources": {
                "evidence_dir": "/custom/evidence",
                "freee_export_dir": "/custom/freee",
                "kintone_export_dir": "/custom/kintone",
            }
        }
        yaml_path: Path = config_dir / "data_sources.yaml"
        with open(yaml_path, "w", encoding="utf-8") as f:
            yaml.dump(yaml_content, f)
        result: dict[str, Any] = load_yaml_config(config_dir)
        assert "sources" in result
        assert result["sources"]["evidence_dir"] == "/custom/evidence"

    def test_load_yaml_config_output_paths(self, tmp_path: Path) -> None:
        config_dir: Path = tmp_path / "config"
        config_dir.mkdir()
        yaml_content: dict[str, Any] = {
            "paths": {
                "match_result_dir": "/output/match",
                "review_queue_dir": "/output/review",
                "report_dir": "/output/report",
                "log_dir": "/output/log",
            }
        }
        yaml_path: Path = config_dir / "output_paths.yaml"
        with open(yaml_path, "w", encoding="utf-8") as f:
            yaml.dump(yaml_content, f)
        result: dict[str, Any] = load_yaml_config(config_dir)
        assert "paths" in result
        assert result["paths"]["match_result_dir"] == "/output/match"

    def test_load_yaml_config_matching_rules(self, tmp_path: Path) -> None:
        config_dir: Path = tmp_path / "config"
        config_dir.mkdir()
        yaml_content: dict[str, Any] = {
            "header_level": {
                "primary_keys": ["key1", "key2"],
                "secondary_keys": ["key3"],
                "amount_tolerance": 5.0,
                "date_tolerance_days": 14,
            }
        }
        yaml_path: Path = config_dir / "matching_rules.yaml"
        with open(yaml_path, "w", encoding="utf-8") as f:
            yaml.dump(yaml_content, f)
        result: dict[str, Any] = load_yaml_config(config_dir)
        assert "header_level" in result
        assert result["header_level"]["amount_tolerance"] == 5.0

    def test_load_runtime_config_merges_yaml(self, tmp_path: Path) -> None:
        config_dir: Path = tmp_path / "config"
        config_dir.mkdir()
        yaml_content: dict[str, Any] = {
            "sources": {
                "evidence_dir": "/test/evidence",
            },
            "paths": {
                "match_result_dir": "/test/match",
            },
            "header_level": {
                "amount_tolerance": 10.0,
            },
        }
        yaml_path: Path = config_dir / "data_sources.yaml"
        with open(yaml_path, "w", encoding="utf-8") as f:
            yaml.dump(yaml_content, f)
        config: RuntimeConfig = load_runtime_config(config_dir)
        assert config.evidence_dir == Path("/test/evidence")
        assert config.output_paths.match_result_dir == Path("/test/match")
        assert config.matching_rules.amount_tolerance == 10.0

    def test_load_yaml_config_invalid_yaml(self, tmp_path: Path) -> None:
        config_dir: Path = tmp_path / "config"
        config_dir.mkdir()
        yaml_path: Path = config_dir / "data_sources.yaml"
        with open(yaml_path, "w", encoding="utf-8") as f:
            f.write("invalid: [yaml: content")
        result: dict[str, Any] = load_yaml_config(config_dir)
        assert result == {}

    def test_load_runtime_config_default_primary_keys(self, tmp_path: Path) -> None:
        config: RuntimeConfig = load_runtime_config(tmp_path / "config")
        assert "purchase_request_no" in config.matching_rules.primary_keys
        assert "reference_number" in config.matching_rules.primary_keys

    def test_load_runtime_config_default_secondary_keys(self, tmp_path: Path) -> None:
        config: RuntimeConfig = load_runtime_config(tmp_path / "config")
        assert "vendor_name" in config.matching_rules.secondary_keys
        assert "total_amount" in config.matching_rules.secondary_keys
        assert "document_date" in config.matching_rules.secondary_keys


class TestResultWriter:
    """Tests for result_writer.py"""

    @pytest.fixture
    def writer(self, tmp_path: Path) -> ResultWriter:
        return ResultWriter(
            match_result_dir=tmp_path / "match_results",
            review_queue_dir=tmp_path / "review_queue",
            report_dir=tmp_path / "reports",
            log_dir=tmp_path / "logs",
        )

    def test_init_creates_directories(self, tmp_path: Path) -> None:
        ResultWriter(
            match_result_dir=tmp_path / "match_results",
            review_queue_dir=tmp_path / "review_queue",
            report_dir=tmp_path / "reports",
            log_dir=tmp_path / "logs",
        )
        assert (tmp_path / "match_results").exists()
        assert (tmp_path / "review_queue").exists()
        assert (tmp_path / "reports").exists()
        assert (tmp_path / "logs").exists()

    def test_save_match_results(self, writer: ResultWriter, tmp_path: Path) -> None:
        results: list[dict[str, Any]] = [
            {
                "match_id": "test-001",
                "match_status": "MATCHED",
                "confidence": 1.0,
                "bundle_key": "PR-001",
            }
        ]
        filepath: Path = writer.save_match_results(results)
        assert filepath.exists()
        assert filepath.suffix == ".json"
        assert filepath.name.startswith("match_")
        with open(filepath, encoding="utf-8") as f:
            data: list[dict[str, Any]] = json.load(f)
        assert len(data) == 1
        assert data[0]["match_id"] == "test-001"

    def test_save_match_results_with_batch_id(self, writer: ResultWriter) -> None:
        results: list[dict[str, Any]] = [{"match_id": "test-002", "match_status": "MATCHED"}]
        filepath: Path = writer.save_match_results(results, batch_id="batch123")
        assert "batch123" in filepath.name

    def test_save_review_item(self, writer: ResultWriter) -> None:
        item: dict[str, Any] = {
            "bundle_key": "PR-002",
            "status": "REVIEW",
            "reasons": ["Missing invoice"],
        }
        filepath: Path = writer.save_review_item(item)
        assert filepath.exists()
        assert filepath.suffix == ".json"
        assert filepath.name.startswith("review_")
        with open(filepath, encoding="utf-8") as f:
            data: dict[str, Any] = json.load(f)
        assert data["bundle_key"] == "PR-002"
        assert data["status"] == "REVIEW"

    def test_save_review_item_with_batch_id(self, writer: ResultWriter) -> None:
        item: dict[str, Any] = {"bundle_key": "PR-003"}
        filepath: Path = writer.save_review_item(item, batch_id="batch456")
        assert "batch456" in filepath.name

    def test_save_report_markdown(self, writer: ResultWriter) -> None:
        results: list[dict[str, Any]] = [
            {
                "bundle_key": "PR-001",
                "status": "MATCHED",
                "confidence": 1.0,
                "reasons": [],
            },
            {
                "bundle_key": "PR-002",
                "status": "MISSING_INVOICE",
                "confidence": 0.5,
                "reasons": ["Invoice not found"],
            },
        ]
        filepath: Path = writer.save_report(results, format="markdown")
        assert filepath.exists()
        assert filepath.suffix == ".md"
        assert filepath.name.startswith("report_")
        content: str = filepath.read_text(encoding="utf-8")
        assert "# 3点照合レポート" in content
        assert "MATCHED" in content
        assert "MISSING_INVOICE" in content
        assert "PR-001" in content
        assert "PR-002" in content

    def test_save_report_markdown_with_batch_id(self, writer: ResultWriter) -> None:
        results: list[dict[str, Any]] = [{"bundle_key": "PR-001", "status": "MATCHED", "confidence": 1.0}]
        filepath: Path = writer.save_report(results, batch_id="batch789", format="markdown")
        assert "batch789" in filepath.name

    def test_save_report_json(self, writer: ResultWriter) -> None:
        results: list[dict[str, Any]] = [
            {
                "bundle_key": "PR-003",
                "status": "MATCHED",
                "confidence": 0.95,
                "reasons": [],
            }
        ]
        filepath: Path = writer.save_report(results, format="json")
        assert filepath.exists()
        assert filepath.suffix == ".json"
        assert filepath.name.startswith("report_")
        with open(filepath, encoding="utf-8") as f:
            data: dict[str, Any] = json.load(f)
        assert "timestamp" in data
        assert "total_count" in data
        assert data["total_count"] == 1
        assert "status_counts" in data
        assert "results" in data

    def test_save_report_json_with_batch_id(self, writer: ResultWriter) -> None:
        results: list[dict[str, Any]] = [{"bundle_key": "PR-004", "status": "MATCHED", "confidence": 1.0}]
        filepath: Path = writer.save_report(results, batch_id="batch999", format="json")
        assert "batch999" in filepath.name

    def test_save_report_status_counts(self, writer: ResultWriter) -> None:
        results: list[dict[str, Any]] = [
            {"bundle_key": "PR-001", "status": "MATCHED", "confidence": 1.0},
            {"bundle_key": "PR-002", "status": "MATCHED", "confidence": 1.0},
            {"bundle_key": "PR-003", "status": "MISSING_INVOICE", "confidence": 0.5},
        ]
        filepath: Path = writer.save_report(results, format="json")
        with open(filepath, encoding="utf-8") as f:
            data: dict[str, Any] = json.load(f)
        assert data["status_counts"]["MATCHED"] == 2
        assert data["status_counts"]["MISSING_INVOICE"] == 1

    def test_save_report_markdown_includes_batch_id(self, writer: ResultWriter) -> None:
        results: list[dict[str, Any]] = [{"bundle_key": "PR-001", "status": "MATCHED", "confidence": 1.0}]
        filepath: Path = writer.save_report(results, batch_id="mybatch", format="markdown")
        content: str = filepath.read_text(encoding="utf-8")
        assert "mybatch" in content

    def test_save_report_json_includes_batch_id(self, writer: ResultWriter) -> None:
        results: list[dict[str, Any]] = [{"bundle_key": "PR-001", "status": "MATCHED", "confidence": 1.0}]
        filepath: Path = writer.save_report(results, batch_id="mybatch", format="json")
        with open(filepath, encoding="utf-8") as f:
            data: dict[str, Any] = json.load(f)
        assert data["batch_id"] == "mybatch"

    def test_append_log(self, writer: ResultWriter) -> None:
        filepath: Path = writer.append_log("Test message", level="INFO")
        assert filepath.exists()
        assert filepath.suffix == ".jsonl"
        with open(filepath, encoding="utf-8") as f:
            lines: list[str] = f.readlines()
        assert len(lines) == 1
        entry: dict[str, Any] = json.loads(lines[0])
        assert entry["level"] == "INFO"
        assert entry["message"] == "Test message"

    def test_append_log_with_batch_id(self, writer: ResultWriter) -> None:
        filepath: Path = writer.append_log("Test with batch", level="DEBUG", batch_id="batch001")
        with open(filepath, encoding="utf-8") as f:
            entry: dict[str, Any] = json.loads(f.read())
        assert entry["batch_id"] == "batch001"
