"""Logging utilities with PII/secret masking and structured JSON output."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

__all__ = [
    "mask_secrets",
    "SENSITIVE_PATTERNS",
    "StructuredLoggingFormatter",
    "SensitiveDataFilter",
    "configure_secure_logging",
]

SENSITIVE_PATTERNS: list[tuple[str, str]] = [
    (
        r"(?i)(api[_-]?token|access[_-]?token|auth[_-]?token|bearer)\s*[=:]\s*['\"]?([a-zA-Z0-9_\-\.]+)['\"]?",
        r"\1=***MASKED***",
    ),
    (r"(?i)(password|passwd|pwd)\s*[=:]\s*['\"]?([^\s'\"]+)['\"]?", r"\1=***MASKED***"),
    (r"(?i)(secret|api[_-]?key|private[_-]?key)\s*[=:]\s*['\"]?([a-zA-Z0-9_\-\.]+)['\"]?", r"\1=***MASKED***"),
    (r"\b[4-6][0-9]{3}[\s\-]?[0-9]{4}[\s\-]?[0-9]{4}[\s\-]?[0-9]{4}\b", "***CARD-MASKED***"),
    (r"\b[0-9]{3}[\s\-]?[0-9]{4}[\s\-]?[0-9]{4}\b", "***PHONE-MASKED***"),
    (r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b", "***EMAIL-MASKED***"),
    (r"\b[0-9]{4}[\s\-]?[0-9]{4}[\s\-]?[0-9]{4}[\s\-]?[0-9]{3,4}\b", "***SSN-MASKED***"),
    (r"Bearer\s+[a-zA-Z0-9_\-\.]+", "Bearer ***MASKED***"),
    (r"x-api-key:\s*[a-zA-Z0-9_\-]+", "x-api-key: ***MASKED***"),
]


def mask_secrets(text: str) -> str:
    """Mask sensitive information in text using regex patterns.

    Args:
        text: Input text that may contain sensitive information.

    Returns:
        Text with sensitive patterns replaced by mask placeholders.
    """
    masked_text = text
    for pattern, replacement in SENSITIVE_PATTERNS:
        masked_text = re.sub(pattern, replacement, masked_text)
    return masked_text


class StructuredLoggingFormatter(logging.Formatter):
    """JSON structured logging formatter.

    Outputs log records as JSON objects with timestamp, level, message,
    and additional contextual information.
    """

    def __init__(
        self,
        *,
        include_extra: bool = True,
        timestamp_format: str = "iso",
        timezone_name: str = "UTC",
    ) -> None:
        """Initialize the formatter.

        Args:
            include_extra: Whether to include extra fields from the log record.
            timestamp_format: Format for timestamps ('iso' or strftime pattern).
            timezone_name: Timezone name for timestamps.
        """
        super().__init__()
        self.include_extra = include_extra
        self.timestamp_format = timestamp_format
        self.timezone_name = timezone_name

    def format(self, record: logging.LogRecord) -> str:
        """Format the log record as a JSON string.

        Args:
            record: The log record to format.

        Returns:
            JSON-formatted log string.
        """
        log_data: dict[str, Any] = {
            "timestamp": self._format_timestamp(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        if record.stack_info:
            log_data["stack_trace"] = self.formatStack(record.stack_info)

        if self.include_extra:
            extra_fields = self._extract_extra_fields(record)
            if extra_fields:
                log_data["extra"] = extra_fields

        return json.dumps(log_data, ensure_ascii=False, default=str)

    def _format_timestamp(self, record: logging.LogRecord) -> str:
        """Format timestamp for the log record.

        Args:
            record: The log record.

        Returns:
            Formatted timestamp string.
        """
        dt = datetime.fromtimestamp(record.created, tz=timezone.utc)

        if self.timestamp_format == "iso":
            return dt.isoformat()
        return dt.strftime(self.timestamp_format)

    def _extract_extra_fields(self, record: logging.LogRecord) -> dict[str, Any]:
        """Extract extra fields from the log record.

        Args:
            record: The log record.

        Returns:
            Dictionary of extra fields.
        """
        standard_attrs = {
            "name",
            "msg",
            "args",
            "created",
            "filename",
            "funcName",
            "levelname",
            "levelno",
            "lineno",
            "module",
            "msecs",
            "pathname",
            "process",
            "processName",
            "relativeCreated",
            "stack_info",
            "exc_info",
            "exc_text",
            "thread",
            "threadName",
            "message",
            "asctime",
        }

        return {
            key: value
            for key, value in record.__dict__.items()
            if key not in standard_attrs and not key.startswith("_")
        }


class SensitiveDataFilter(logging.Filter):
    """Logging filter that masks sensitive data in log messages.

    This filter automatically masks PII, API tokens, passwords,
    credit card numbers, and other sensitive patterns.
    """

    def __init__(self, *, mask_patterns: list[tuple[str, str]] | None = None) -> None:
        """Initialize the filter.

        Args:
            mask_patterns: Optional custom patterns for masking.
                          If None, uses default SENSITIVE_PATTERNS.
        """
        super().__init__()
        self.mask_patterns = mask_patterns if mask_patterns is not None else SENSITIVE_PATTERNS

    def filter(self, record: logging.LogRecord) -> bool:
        """Filter and mask sensitive data in the log record.

        Args:
            record: The log record to filter.

        Returns:
            Always True (allows all records after masking).
        """
        record.msg = self._mask_text(record.msg)

        if record.args:
            record.args = self._mask_args(record.args)

        for attr_name in dir(record):
            if not attr_name.startswith("_") and attr_name not in ("msg", "args", "getMessage"):
                try:
                    attr_value = getattr(record, attr_name)
                    if isinstance(attr_value, str):
                        masked_value = self._mask_text(attr_value)
                        if masked_value != attr_value:
                            setattr(record, attr_name, masked_value)
                except (AttributeError, TypeError):
                    pass

        return True

    def _mask_text(self, text: str) -> str:
        """Mask sensitive patterns in text.

        Args:
            text: Text to mask.

        Returns:
            Masked text.
        """
        if not isinstance(text, str):
            return text

        masked_text = text
        for pattern, replacement in self.mask_patterns:
            masked_text = re.sub(pattern, replacement, masked_text)
        return masked_text

    def _mask_args(self, args: Any) -> Any:
        """Mask sensitive data in log record arguments.

        Args:
            args: The arguments to mask.

        Returns:
            Masked arguments.
        """
        if isinstance(args, dict):
            return {self._mask_text(str(k)): self._mask_value(v) for k, v in args.items()}
        elif isinstance(args, tuple):
            return tuple(self._mask_value(arg) for arg in args)
        elif isinstance(args, list):
            return [self._mask_value(arg) for arg in args]
        return args

    def _mask_value(self, value: Any) -> Any:
        """Mask a single value.

        Args:
            value: The value to potentially mask.

        Returns:
            Masked value if string, otherwise original value.
        """
        if isinstance(value, str):
            return self._mask_text(value)
        return value


def configure_secure_logging(
    *,
    level: int = logging.INFO,
    json_output: bool = True,
    mask_secrets_enabled: bool = True,
) -> None:
    """Configure secure logging with sensitive data masking.

    Args:
        level: Logging level (default: INFO).
        json_output: Whether to use JSON structured output (default: True).
        mask_secrets_enabled: Whether to enable secret masking (default: True).
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    handler = logging.StreamHandler()

    if json_output:
        handler.setFormatter(StructuredLoggingFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))

    if mask_secrets_enabled:
        handler.addFilter(SensitiveDataFilter())

    root_logger.addHandler(handler)
