"""Batch state management with idempotency and partial resume support."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

__all__ = [
    "BatchStatus",
    "BatchState",
    "BatchStateManager",
    "BatchStateError",
]


class BatchStatus(str, Enum):
    """Status of a batch operation."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class BatchStateError(Exception):
    """Raised when batch state operations fail."""

    pass


@dataclass
class BatchState:
    """Represents the state of a batch operation.

    Attributes:
        batch_id: Unique identifier for the batch.
        status: Current status of the batch.
        total_items: Total number of items to process.
        completed_items: Set of completed item IDs.
        failed_items: Dictionary mapping failed item IDs to error messages.
        pending_items: List of item IDs yet to be processed.
        started_at: Timestamp when the batch started.
        updated_at: Timestamp when the state was last updated.
        metadata: Additional metadata for the batch.
    """

    batch_id: str
    status: BatchStatus = BatchStatus.PENDING
    total_items: int = 0
    completed_items: set[str] = field(default_factory=set)
    failed_items: dict[str, str] = field(default_factory=dict)
    pending_items: list[str] = field(default_factory=list)
    started_at: datetime | None = None
    updated_at: datetime | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert batch state to a dictionary for JSON serialization.

        Returns:
            Dictionary representation of the batch state.
        """
        return {
            "batch_id": self.batch_id,
            "status": self.status.value,
            "total_items": self.total_items,
            "completed_items": sorted(list(self.completed_items)),
            "failed_items": dict(self.failed_items),
            "pending_items": list(self.pending_items),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BatchState:
        """Create a BatchState instance from a dictionary.

        Args:
            data: Dictionary containing batch state data.

        Returns:
            BatchState instance.

        Raises:
            BatchStateError: If required fields are missing or invalid.
        """
        try:
            return cls(
                batch_id=data["batch_id"],
                status=BatchStatus(data.get("status", BatchStatus.PENDING.value)),
                total_items=data.get("total_items", 0),
                completed_items=set(data.get("completed_items", [])),
                failed_items=data.get("failed_items", {}),
                pending_items=data.get("pending_items", []),
                started_at=(datetime.fromisoformat(data["started_at"]) if data.get("started_at") else None),
                updated_at=(datetime.fromisoformat(data["updated_at"]) if data.get("updated_at") else None),
                metadata=data.get("metadata", {}),
            )
        except (KeyError, ValueError) as e:
            raise BatchStateError(f"Invalid batch state data: {e}") from e


class BatchStateManager:
    """Manages batch operation state with persistence and resume support.

    This class provides idempotent operations for saving, loading, and updating
    batch state, enabling partial resume of interrupted batch operations.

    Attributes:
        state_file: Path to the JSON state file.
        state: Current batch state.
    """

    def __init__(self, state_file: str | Path, batch_id: str | None = None) -> None:
        """Initialize the batch state manager.

        Args:
            state_file: Path to the JSON file for state persistence.
            batch_id: Optional batch ID. If None and state file exists, loads from file.
        """
        self.state_file = Path(state_file)
        self._state: BatchState | None = None

        if self.state_file.exists():
            try:
                self._state = self._load_from_file()
            except BatchStateError:
                if batch_id:
                    self._state = BatchState(batch_id=batch_id)
                else:
                    raise
        elif batch_id:
            self._state = BatchState(batch_id=batch_id)
        else:
            raise BatchStateError("Either batch_id must be provided or state_file must exist with valid state")

    @property
    def state(self) -> BatchState:
        """Get the current batch state.

        Returns:
            Current BatchState instance.

        Raises:
            BatchStateError: If state is not initialized.
        """
        if self._state is None:
            raise BatchStateError("Batch state not initialized")
        return self._state

    def _load_from_file(self) -> BatchState:
        """Load batch state from the state file.

        Returns:
            Loaded BatchState instance.

        Raises:
            BatchStateError: If file cannot be read or parsed.
        """
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return BatchState.from_dict(data)
        except FileNotFoundError as e:
            raise BatchStateError(f"State file not found: {self.state_file}") from e
        except json.JSONDecodeError as e:
            raise BatchStateError(f"Invalid JSON in state file: {e}") from e
        except OSError as e:
            raise BatchStateError(f"Error reading state file: {e}") from e

    def _save_to_file(self) -> None:
        """Save current batch state to the state file.

        Raises:
            BatchStateError: If file cannot be written.
        """
        try:
            self.state_file.parent.mkdir(parents=True, exist_ok=True)

            temp_file = self.state_file.with_suffix(".tmp")
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(self.state.to_dict(), f, indent=2, ensure_ascii=False)

            temp_file.replace(self.state_file)
        except OSError as e:
            raise BatchStateError(f"Error saving state file: {e}") from e

    def save_state(self) -> None:
        """Save the current batch state to the state file.

        This operation is idempotent and can be called multiple times safely.

        Raises:
            BatchStateError: If save operation fails.
        """
        self.state.updated_at = datetime.now(timezone.utc)
        self._save_to_file()
        logger.debug(f"Batch state saved: batch_id={self.state.batch_id}")

    def load_state(self) -> BatchState:
        """Load batch state from the state file.

        Returns:
            Loaded BatchState instance.

        Raises:
            BatchStateError: If load operation fails.
        """
        self._state = self._load_from_file()
        return self.state

    def initialize(
        self,
        total_items: int,
        item_ids: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Initialize the batch with item information.

        This operation is idempotent - calling multiple times with the same
        parameters has no additional effect.

        Args:
            total_items: Total number of items to process.
            item_ids: Optional list of all item IDs. If None, generates from total_items.
            metadata: Optional metadata to store with the batch.

        Raises:
            BatchStateError: If batch is already running or completed.
        """
        if self.state.status == BatchStatus.RUNNING:
            raise BatchStateError("Cannot initialize a running batch")

        if self.state.status in (BatchStatus.COMPLETED, BatchStatus.FAILED):
            raise BatchStateError("Cannot reinitialize a completed or failed batch")

        if self.state.status == BatchStatus.PENDING:
            self.state.total_items = total_items

            if item_ids is not None:
                self.state.pending_items = [
                    item_id
                    for item_id in item_ids
                    if item_id not in self.state.completed_items and item_id not in self.state.failed_items
                ]
            else:
                self.state.pending_items = [
                    str(i) for i in range(total_items) if str(i) not in self.state.completed_items
                ]

            if metadata:
                self.state.metadata.update(metadata)

            self.state.started_at = datetime.now(timezone.utc)
            self.state.status = BatchStatus.RUNNING
            self.save_state()

    def mark_completed(self, item_id: str) -> None:
        """Mark an item as successfully completed.

        This operation is idempotent - marking the same item multiple times
        has no additional effect.

        Args:
            item_id: ID of the completed item.

        Raises:
            BatchStateError: If save operation fails.
        """
        if item_id in self.state.completed_items:
            logger.debug(f"Item already marked as completed: {item_id}")
            return

        self.state.completed_items.add(item_id)

        if item_id in self.state.pending_items:
            self.state.pending_items.remove(item_id)

        if item_id in self.state.failed_items:
            del self.state.failed_items[item_id]

        if len(self.state.pending_items) == 0 and len(self.state.failed_items) == 0:
            self.state.status = BatchStatus.COMPLETED

        self.save_state()
        logger.debug(f"Item marked as completed: {item_id}")

    def mark_failed(self, item_id: str, error_message: str) -> None:
        """Mark an item as failed with an error message.

        This operation is idempotent - marking the same item multiple times
        updates the error message but has no other effect.

        Args:
            item_id: ID of the failed item.
            error_message: Error message describing the failure.

        Raises:
            BatchStateError: If save operation fails.
        """
        self.state.failed_items[item_id] = error_message

        if item_id in self.state.pending_items:
            self.state.pending_items.remove(item_id)

        if item_id in self.state.completed_items:
            self.state.completed_items.discard(item_id)

        self.save_state()
        logger.debug(f"Item marked as failed: {item_id}")

    def can_resume(self) -> bool:
        """Check if the batch can be resumed.

        A batch can be resumed if it was interrupted while running,
        or if it has pending or failed items.

        Returns:
            True if the batch can be resumed, False otherwise.
        """
        if self.state.status == BatchStatus.COMPLETED:
            return False

        if self.state.status in (BatchStatus.RUNNING, BatchStatus.PAUSED, BatchStatus.FAILED):
            return len(self.state.pending_items) > 0 or len(self.state.failed_items) > 0

        return len(self.state.pending_items) > 0

    def get_progress(self) -> dict[str, Any]:
        """Get the current progress of the batch.

        Returns:
            Dictionary containing progress information:
                - batch_id: Batch identifier
                - status: Current status
                - total_items: Total number of items
                - completed_count: Number of completed items
                - failed_count: Number of failed items
                - pending_count: Number of pending items
                - progress_percentage: Completion percentage
                - elapsed_seconds: Time elapsed since batch started
        """
        completed_count = len(self.state.completed_items)
        failed_count = len(self.state.failed_items)
        pending_count = len(self.state.pending_items)
        total_processed = completed_count + failed_count

        progress_percentage = 0.0
        if self.state.total_items > 0:
            progress_percentage = (total_processed / self.state.total_items) * 100

        elapsed_seconds = 0.0
        if self.state.started_at:
            elapsed_seconds = (datetime.now(timezone.utc) - self.state.started_at).total_seconds()

        return {
            "batch_id": self.state.batch_id,
            "status": self.state.status.value,
            "total_items": self.state.total_items,
            "completed_count": completed_count,
            "failed_count": failed_count,
            "pending_count": pending_count,
            "progress_percentage": round(progress_percentage, 2),
            "elapsed_seconds": round(elapsed_seconds, 2),
        }

    def get_pending_items(self) -> list[str]:
        """Get the list of pending item IDs.

        Returns:
            List of item IDs that have not been processed yet.
        """
        return list(self.state.pending_items)

    def get_failed_items(self) -> dict[str, str]:
        """Get the dictionary of failed items and their error messages.

        Returns:
            Dictionary mapping failed item IDs to error messages.
        """
        return dict(self.state.failed_items)

    def get_completed_items(self) -> list[str]:
        """Get the list of completed item IDs.

        Returns:
            List of item IDs that have been successfully completed.
        """
        return list(self.state.completed_items)

    def retry_failed(self) -> list[str]:
        """Move all failed items back to pending for retry.

        Returns:
            List of item IDs that were moved to pending.
        """
        failed_ids = list(self.state.failed_items.keys())
        self.state.pending_items.extend(failed_ids)
        self.state.failed_items.clear()
        self.state.status = BatchStatus.RUNNING
        self.save_state()

        logger.info(f"Retrying {len(failed_ids)} failed items")
        return failed_ids

    def pause(self) -> None:
        """Pause the batch operation.

        Raises:
            BatchStateError: If batch is not running.
        """
        if self.state.status != BatchStatus.RUNNING:
            raise BatchStateError("Can only pause a running batch")

        self.state.status = BatchStatus.PAUSED
        self.save_state()
        logger.info(f"Batch paused: {self.state.batch_id}")

    def resume(self) -> None:
        """Resume a paused batch operation.

        Raises:
            BatchStateError: If batch is not paused.
        """
        if self.state.status != BatchStatus.PAUSED:
            raise BatchStateError("Can only resume a paused batch")

        self.state.status = BatchStatus.RUNNING
        self.save_state()
        logger.info(f"Batch resumed: {self.state.batch_id}")

    def reset(self) -> None:
        """Reset the batch state, clearing all progress.

        This operation is idempotent and can be called multiple times safely.
        """
        batch_id = self.state.batch_id
        self._state = BatchState(batch_id=batch_id)
        self.save_state()
        logger.info(f"Batch reset: {batch_id}")
