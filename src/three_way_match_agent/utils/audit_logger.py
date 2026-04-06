"""Audit logger with JSON Lines output and PII masking."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any

from .logging_utils import mask_secrets


class EventType(str, Enum):
    MATCH_EVENT = "match_event"
    API_CALL = "api_call"
    ERROR = "error"
    BATCH_START = "batch_start"
    BATCH_END = "batch_end"


class AuditLogger:
    """Audit logger with JSON Lines output, PII masking, and date-based log rotation."""

    def __init__(
        self,
        log_dir: str | Path,
        *,
        batch_id: str | None = None,
        mask_pii: bool = True,
        timezone_name: str = "UTC",
    ) -> None:
        self.log_dir = Path(log_dir)
        self.batch_id = batch_id
        self.mask_pii = mask_pii
        self.timezone_name = timezone_name
        self._current_file_path: Path | None = None
        self._current_file_date: str | None = None
        self._ensure_log_dir()

    def _ensure_log_dir(self) -> None:
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def _get_current_date(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def _get_log_file_path(self) -> Path:
        current_date = self._get_current_date()
        if self._current_file_date != current_date or self._current_file_path is None:
            self._current_file_date = current_date
            self._current_file_path = self.log_dir / f"audit_{current_date}.jsonl"
        return self._current_file_path

    def _mask_data(self, data: Any) -> Any:
        if not self.mask_pii:
            return data
        if isinstance(data, str):
            return mask_secrets(data)
        elif isinstance(data, dict):
            return {k: self._mask_data(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._mask_data(item) for item in data]
        elif isinstance(data, tuple):
            return tuple(self._mask_data(item) for item in data)
        return data

    def _write_log_entry(self, entry: dict[str, Any]) -> None:
        entry = self._mask_data(entry)
        log_path = self._get_log_file_path()
        line = json.dumps(entry, ensure_ascii=False, default=str)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def _create_base_entry(self, event_type: EventType) -> dict[str, Any]:
        entry: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type.value,
            "timezone": self.timezone_name,
        }
        if self.batch_id:
            entry["batch_id"] = self.batch_id
        return entry

    def log_match_event(
        self,
        *,
        match_result: str,
        document_ids: dict[str, str] | None = None,
        match_score: float | None = None,
        match_details: dict[str, Any] | None = None,
        additional_info: dict[str, Any] | None = None,
    ) -> None:
        entry = self._create_base_entry(EventType.MATCH_EVENT)
        entry["match_result"] = match_result
        if document_ids:
            entry["document_ids"] = document_ids
        if match_score is not None:
            entry["match_score"] = match_score
        if match_details:
            entry["match_details"] = match_details
        if additional_info:
            entry["additional_info"] = additional_info
        self._write_log_entry(entry)

    def log_api_call(
        self,
        *,
        api_name: str,
        endpoint: str,
        method: str,
        status_code: int | None = None,
        response_time_ms: float | None = None,
        request_params: dict[str, Any] | None = None,
        response_summary: dict[str, Any] | None = None,
        error_message: str | None = None,
    ) -> None:
        entry = self._create_base_entry(EventType.API_CALL)
        entry["api_name"] = api_name
        entry["endpoint"] = endpoint
        entry["method"] = method
        if status_code is not None:
            entry["status_code"] = status_code
        if response_time_ms is not None:
            entry["response_time_ms"] = response_time_ms
        if request_params:
            entry["request_params"] = request_params
        if response_summary:
            entry["response_summary"] = response_summary
        if error_message:
            entry["error_message"] = error_message
        self._write_log_entry(entry)

    def log_error(
        self,
        *,
        error_type: str,
        error_message: str,
        stack_trace: str | None = None,
        context: dict[str, Any] | None = None,
        recoverable: bool = False,
    ) -> None:
        entry = self._create_base_entry(EventType.ERROR)
        entry["error_type"] = error_type
        entry["error_message"] = error_message
        entry["recoverable"] = recoverable
        if stack_trace:
            entry["stack_trace"] = stack_trace
        if context:
            entry["context"] = context
        self._write_log_entry(entry)

    def log_batch_start(
        self,
        *,
        total_items: int | None = None,
        batch_config: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        entry = self._create_base_entry(EventType.BATCH_START)
        if total_items is not None:
            entry["total_items"] = total_items
        if batch_config:
            entry["batch_config"] = batch_config
        if metadata:
            entry["metadata"] = metadata
        self._write_log_entry(entry)

    def log_batch_end(
        self,
        *,
        status: str,
        processed_items: int | None = None,
        successful_items: int | None = None,
        failed_items: int | None = None,
        duration_seconds: float | None = None,
        summary: dict[str, Any] | None = None,
    ) -> None:
        entry = self._create_base_entry(EventType.BATCH_END)
        entry["status"] = status
        if processed_items is not None:
            entry["processed_items"] = processed_items
        if successful_items is not None:
            entry["successful_items"] = successful_items
        if failed_items is not None:
            entry["failed_items"] = failed_items
        if duration_seconds is not None:
            entry["duration_seconds"] = duration_seconds
        if summary:
            entry["summary"] = summary
        self._write_log_entry(entry)

    def set_batch_id(self, batch_id: str) -> None:
        self.batch_id = batch_id

    def get_current_log_file(self) -> Path:
        return self._get_log_file_path()

    def rotate_log(self) -> Path:
        return self._get_log_file_path()
