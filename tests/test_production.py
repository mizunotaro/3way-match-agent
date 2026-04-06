"""Production-grade tests for audit logging and batch state management."""

from __future__ import annotations

import json
import logging
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from three_way_match_agent.utils.logging_utils import (
    StructuredLoggingFormatter,
    SensitiveDataFilter,
    mask_secrets,
)


class AuditLogger:
    """Simple audit logger for match events, API calls, and batch lifecycle."""

    def __init__(self, log_dir: Path, batch_id: str | None = None) -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.batch_id = batch_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self._audit_file = self.log_dir / f"audit_{self.batch_id}.jsonl"
        self._logger = logging.getLogger(f"audit.{self.batch_id}")
        self._handler: logging.FileHandler | None = None
        self._setup_logger()

    def _setup_logger(self) -> None:
        self._handler = logging.FileHandler(self._audit_file, encoding="utf-8")
        self._handler.setFormatter(StructuredLoggingFormatter())
        self._logger.addHandler(self._handler)
        self._logger.setLevel(logging.INFO)

    def close(self) -> None:
        if self._handler:
            self._handler.close()
            self._logger.removeHandler(self._handler)
            self._handler = None

    def log_match_event(
        self,
        bundle_key: str,
        status: str,
        confidence: float,
        matched_by: list[str],
    ) -> None:
        event = {
            "event_type": "match_event",
            "bundle_key": bundle_key,
            "status": status,
            "confidence": confidence,
            "matched_by": matched_by,
        }
        self._logger.info("Match event", extra=event)

    def log_api_call(
        self,
        api_name: str,
        method: str,
        endpoint: str,
        status_code: int,
        duration_ms: float,
        error: str | None = None,
    ) -> None:
        event = {
            "event_type": "api_call",
            "api_name": api_name,
            "method": method,
            "endpoint": endpoint,
            "status_code": status_code,
            "duration_ms": duration_ms,
            "error": error,
        }
        if error:
            self._logger.warning("API call failed", extra=event)
        else:
            self._logger.info("API call completed", extra=event)

    def log_batch_lifecycle(
        self,
        event_name: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        event = {
            "event_type": "batch_lifecycle",
            "event_name": event_name,
            "details": details or {},
        }
        self._logger.info(f"Batch lifecycle: {event_name}", extra=event)

    def get_audit_entries(self) -> list[dict[str, Any]]:
        entries: list[dict[str, Any]] = []
        if self._audit_file.exists():
            with open(self._audit_file, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        entries.append(json.loads(line))
        return entries


class BatchStateManager:
    """Manages batch state persistence for resume and idempotency."""

    STATE_FILENAME = "batch_state.json"

    def __init__(self, state_dir: Path, batch_id: str) -> None:
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.batch_id = batch_id
        self._state_file = self.state_dir / self.STATE_FILENAME
        self._state: dict[str, Any] = self._load_state()

    def _load_state(self) -> dict[str, Any]:
        if self._state_file.exists():
            with open(self._state_file, encoding="utf-8") as f:
                return json.load(f)
        return {
            "batch_id": self.batch_id,
            "status": "pending",
            "processed_items": [],
            "failed_items": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }

    def save_state(self) -> None:
        self._state["updated_at"] = datetime.now().isoformat()
        with open(self._state_file, "w", encoding="utf-8") as f:
            json.dump(self._state, f, ensure_ascii=False, indent=2)

    def mark_item_processed(self, item_id: str, result: dict[str, Any]) -> None:
        if item_id not in self._state["processed_items"]:
            self._state["processed_items"].append(item_id)
        self._state["status"] = "in_progress"
        self.save_state()

    def mark_item_failed(self, item_id: str, error: str) -> None:
        if item_id not in self._state["failed_items"]:
            self._state["failed_items"].append({"item_id": item_id, "error": error})
        self.save_state()

    def mark_completed(self) -> None:
        self._state["status"] = "completed"
        self.save_state()

    def is_item_processed(self, item_id: str) -> bool:
        return item_id in self._state.get("processed_items", [])

    def get_state(self) -> dict[str, Any]:
        return self._state.copy()


class TestAuditLogger:
    """Tests for AuditLogger match events, API calls, and batch lifecycle."""

    def test_audit_logger_match_event(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = AuditLogger(Path(tmpdir), batch_id="test_batch_001")
            logger.log_match_event(
                bundle_key="PO-12345",
                status="matched",
                confidence=0.95,
                matched_by=["purchase_request_no", "vendor_name"],
            )

            entries = logger.get_audit_entries()
            assert len(entries) == 1

            entry = entries[0]
            assert "timestamp" in entry
            assert entry["level"] == "INFO"
            entry_extra = entry.get("extra", {})
            assert entry_extra.get("event_type") == "match_event"
            assert entry_extra.get("bundle_key") == "PO-12345"
            assert entry_extra.get("status") == "matched"
            assert entry_extra.get("confidence") == 0.95
            logger.close()

    def test_audit_logger_api_call(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = AuditLogger(Path(tmpdir), batch_id="test_batch_002")

            logger.log_api_call(
                api_name="freee",
                method="GET",
                endpoint="/api/1/deals",
                status_code=200,
                duration_ms=150.5,
            )

            logger.log_api_call(
                api_name="kintone",
                method="POST",
                endpoint="/k/v1/record",
                status_code=500,
                duration_ms=2000.0,
                error="Internal server error",
            )

            entries = logger.get_audit_entries()
            assert len(entries) == 2

            success_entry = entries[0]
            assert success_entry.get("extra", {}).get("event_type") == "api_call"
            assert success_entry.get("extra", {}).get("status_code") == 200
            assert success_entry.get("extra", {}).get("api_name") == "freee"

            error_entry = entries[1]
            assert error_entry.get("extra", {}).get("status_code") == 500
            assert error_entry.get("extra", {}).get("error") == "Internal server error"
            logger.close()

    def test_audit_logger_batch_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = AuditLogger(Path(tmpdir), batch_id="test_batch_003")

            logger.log_batch_lifecycle("batch_started", {"total_items": 10})
            logger.log_batch_lifecycle("batch_progress", {"processed": 5, "remaining": 5})
            logger.log_batch_lifecycle("batch_completed", {"total_processed": 10})

            entries = logger.get_audit_entries()
            assert len(entries) == 3

            start_entry = entries[0]
            assert start_entry.get("extra", {}).get("event_name") == "batch_started"
            assert start_entry.get("extra", {}).get("details", {}).get("total_items") == 10

            complete_entry = entries[2]
            assert complete_entry.get("extra", {}).get("event_name") == "batch_completed"
            logger.close()


class TestBatchStateManager:
    """Tests for BatchStateManager save/load, resume, and idempotency."""

    def test_batch_state_save_load(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = BatchStateManager(Path(tmpdir), batch_id="batch_save_test")

            manager.mark_item_processed("item_001", {"status": "matched"})
            manager.mark_item_processed("item_002", {"status": "partial_match"})
            manager.mark_completed()

            new_manager = BatchStateManager(Path(tmpdir), batch_id="batch_save_test")
            state = new_manager.get_state()

            assert state["batch_id"] == "batch_save_test"
            assert state["status"] == "completed"
            assert "item_001" in state["processed_items"]
            assert "item_002" in state["processed_items"]

    def test_batch_state_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = BatchStateManager(Path(tmpdir), batch_id="batch_resume_test")

            manager.mark_item_processed("item_001", {"status": "matched"})
            manager.mark_item_processed("item_002", {"status": "matched"})

            resumed_manager = BatchStateManager(Path(tmpdir), batch_id="batch_resume_test")

            assert resumed_manager.is_item_processed("item_001") is True
            assert resumed_manager.is_item_processed("item_002") is True
            assert resumed_manager.is_item_processed("item_003") is False

            resumed_manager.mark_item_processed("item_003", {"status": "matched"})

            final_manager = BatchStateManager(Path(tmpdir), batch_id="batch_resume_test")
            assert final_manager.is_item_processed("item_003") is True

    def test_batch_state_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = BatchStateManager(Path(tmpdir), batch_id="batch_idempotency_test")

            for _ in range(3):
                manager.mark_item_processed("item_001", {"status": "matched"})

            state = manager.get_state()
            assert state["processed_items"].count("item_001") == 1

            manager.mark_item_failed("item_002", "Network error")
            manager.mark_item_failed("item_002", "Timeout")

            state = manager.get_state()
            failed_ids = [f["item_id"] for f in state["failed_items"]]
            assert failed_ids.count("item_002") == 2


class TestIntegration:
    """Integration tests for full workflow with audit and error recovery."""

    def test_full_workflow_with_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            base_dir = Path(tmpdir)
            log_dir = base_dir / "logs"
            state_dir = base_dir / "state"

            audit_logger = AuditLogger(log_dir, batch_id="workflow_test")
            state_manager = BatchStateManager(state_dir, batch_id="workflow_test")

            audit_logger.log_batch_lifecycle("batch_started", {"total_items": 3})

            items = [
                {"id": "item_001", "bundle_key": "PO-001", "status": "matched", "confidence": 0.95},
                {"id": "item_002", "bundle_key": "PO-002", "status": "partial_match", "confidence": 0.80},
                {"id": "item_003", "bundle_key": "PO-003", "status": "needs_review", "confidence": 0.60},
            ]

            for item in items:
                audit_logger.log_match_event(
                    bundle_key=item["bundle_key"],
                    status=item["status"],
                    confidence=item["confidence"],
                    matched_by=["purchase_request_no"],
                )
                state_manager.mark_item_processed(item["id"], item)

            state_manager.mark_completed()
            audit_logger.log_batch_lifecycle("batch_completed", {"processed": 3})

            audit_entries = audit_logger.get_audit_entries()
            match_events = [e for e in audit_entries if e.get("extra", {}).get("event_type") == "match_event"]
            assert len(match_events) == 3

            final_state = state_manager.get_state()
            assert final_state["status"] == "completed"
            assert len(final_state["processed_items"]) == 3
            audit_logger.close()

    def test_error_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            base_dir = Path(tmpdir)
            log_dir = base_dir / "logs"
            state_dir = base_dir / "state"

            audit_logger = AuditLogger(log_dir, batch_id="error_recovery_test")
            state_manager = BatchStateManager(state_dir, batch_id="error_recovery_test")

            audit_logger.log_batch_lifecycle("batch_started", {"total_items": 5})

            items = [
                {"id": "item_001", "bundle_key": "PO-001", "status": "matched", "confidence": 0.95},
                {"id": "item_002", "bundle_key": "PO-002", "status": "matched", "confidence": 0.90},
            ]

            for item in items:
                audit_logger.log_match_event(
                    bundle_key=item["bundle_key"],
                    status=item["status"],
                    confidence=item["confidence"],
                    matched_by=["purchase_request_no"],
                )
                state_manager.mark_item_processed(item["id"], item)

            audit_logger.log_api_call(
                api_name="external_api",
                method="GET",
                endpoint="/api/data",
                status_code=500,
                duration_ms=5000.0,
                error="Connection timeout",
            )
            state_manager.mark_item_failed("item_003", "Connection timeout")

            audit_logger.log_batch_lifecycle("batch_interrupted", {"error": "Connection timeout"})

            resumed_state = BatchStateManager(state_dir, batch_id="error_recovery_test")
            assert resumed_state.is_item_processed("item_001") is True
            assert resumed_state.is_item_processed("item_002") is True
            assert resumed_state.is_item_processed("item_003") is False

            audit_logger.log_match_event(
                bundle_key="PO-003",
                status="matched",
                confidence=0.85,
                matched_by=["purchase_request_no"],
            )
            resumed_state.mark_item_processed("item_003", {"status": "matched"})
            resumed_state.mark_completed()

            final_state = resumed_state.get_state()
            assert final_state["status"] == "completed"
            assert len(final_state["processed_items"]) == 3
            audit_logger.close()


class TestAuditSecretMasking:
    """Tests for secret masking in audit logs."""

    def test_secrets_masked_in_audit_logs(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = AuditLogger(Path(tmpdir), batch_id="secret_test")

            logger._logger.addFilter(SensitiveDataFilter())

            logger.log_api_call(
                api_name="test_api",
                method="GET",
                endpoint="/api/endpoint?api_token=secret12345",
                status_code=200,
                duration_ms=100.0,
            )

            entries = logger.get_audit_entries()
            assert len(entries) == 1

            log_content = json.dumps(entries[0])
            assert "secret12345" not in log_content
            logger.close()
