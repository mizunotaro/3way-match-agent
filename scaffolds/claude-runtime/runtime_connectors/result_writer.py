"""Result writer for persisting match results, review queue, and reports."""

from __future__ import annotations

import csv
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class ResultWriter:
    def __init__(
        self,
        match_result_dir: Path,
        review_queue_dir: Path,
        report_dir: Path,
        log_dir: Path,
    ):
        self.match_result_dir = Path(match_result_dir)
        self.review_queue_dir = Path(review_queue_dir)
        self.report_dir = Path(report_dir)
        self.log_dir = Path(log_dir)
        self._ensure_directories()

    def _ensure_directories(self) -> None:
        self.match_result_dir.mkdir(parents=True, exist_ok=True)
        self.review_queue_dir.mkdir(parents=True, exist_ok=True)
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def save_match_results(
        self,
        results: list[dict[str, Any]],
        batch_id: str | None = None,
    ) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        batch_suffix = f"_{batch_id}" if batch_id else ""
        filename = f"match_{timestamp}{batch_suffix}.json"
        filepath = self.match_result_dir / filename
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)
        logger.info(f"Match results saved to {filepath}")
        return filepath

    def save_review_item(
        self,
        item: dict[str, Any],
        batch_id: str | None = None,
    ) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        batch_suffix = f"_{batch_id}" if batch_id else ""
        filename = f"review_{timestamp}{batch_suffix}.json"
        filepath = self.review_queue_dir / filename
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2, default=str)
        logger.info(f"Review item saved to {filepath}")
        return filepath

    def save_report(
        self,
        results: list[dict[str, Any]],
        batch_id: str | None = None,
        format: str = "markdown",
    ) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        batch_suffix = f"_{batch_id}" if batch_id else ""
        status_counts: dict[str, int] = {}
        for r in results:
            status = r.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        if format == "markdown":
            return self._save_markdown_report(results, status_counts, timestamp, batch_suffix, batch_id)
        else:
            return self._save_json_report(results, status_counts, timestamp, batch_suffix, batch_id)

    def _save_markdown_report(
        self,
        results: list[dict[str, Any]],
        status_counts: dict[str, int],
        timestamp: str,
        batch_suffix: str,
        batch_id: str | None,
    ) -> Path:
        filename = f"report_{timestamp}{batch_suffix}.md"
        filepath = self.report_dir / filename
        lines = [
            "# 3点照合レポート",
            "",
            f"- 実行日時: {timestamp}",
            f"- バッチID: {batch_id or 'N/A'}",
            f"- 処理件数: {len(results)}",
            "",
            "## ステータス別集計",
            "",
        ]
        for status, count in sorted(status_counts.items()):
            lines.append(f"- {status}: {count}")
        lines.append("")
        lines.append("## 詳細結果")
        lines.append("")
        for r in results:
            bundle_key = r.get("bundle_key", "unknown")
            status = r.get("status", "unknown")
            confidence = r.get("confidence", 0.0)
            lines.append(f"### {bundle_key}")
            lines.append(f"- ステータス: {status}")
            lines.append(f"- 信頼度: {confidence:.2f}")
            reasons = r.get("reasons", [])
            if reasons:
                lines.append(f"- 理由: {', '.join(reasons)}")
            lines.append("")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        logger.info(f"Markdown report saved to {filepath}")
        return filepath

    def _save_json_report(
        self,
        results: list[dict[str, Any]],
        status_counts: dict[str, int],
        timestamp: str,
        batch_suffix: str,
        batch_id: str | None,
    ) -> Path:
        filename = f"report_{timestamp}{batch_suffix}.json"
        filepath = self.report_dir / filename
        report_data = {
            "timestamp": timestamp,
            "batch_id": batch_id,
            "total_count": len(results),
            "status_counts": status_counts,
            "results": results,
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2, default=str)
        logger.info(f"JSON report saved to {filepath}")
        return filepath

    def append_log(
        self,
        message: str,
        level: str = "INFO",
        batch_id: str | None = None,
    ) -> Path:
        timestamp = datetime.now().isoformat()
        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "batch_id": batch_id,
            "message": message,
        }
        log_filename = f"log_{datetime.now().strftime('%Y%m%d')}.jsonl"
        filepath = self.log_dir / log_filename
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        return filepath
