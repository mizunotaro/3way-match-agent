"""Tests for http_utils retry/backoff functionality."""

from __future__ import annotations

from three_way_match_agent.adapters.http_utils import (
    json_request,
    _should_retry,
    DEFAULT_TIMEOUT,
    DEFAULT_MAX_RETRIES,
    RETRYABLE_STATUS,
    BASE_RETRY_DELAY,
)


class TestShouldRetry:
    def test_retryable_status_codes(self):
        assert _should_retry(429, 0, 3) is True
        assert _should_retry(500, 0, 3) is True
        assert _should_retry(502, 0, 3) is True
        assert _should_retry(503, 0, 3) is True
        assert _should_retry(504, 0, 3) is True

    def test_non_retryable_status_codes(self):
        assert _should_retry(400, 0, 3) is False
        assert _should_retry(401, 0, 3) is False
        assert _should_retry(403, 0, 3) is False
        assert _should_retry(404, 0, 3) is False

    def test_max_retries_exceeded(self):
        assert _should_retry(500, 3, 3) is False
        assert _should_retry(500, 4, 3) is False

    def test_retry_within_limit(self):
        assert _should_retry(500, 0, 3) is True
        assert _should_retry(500, 1, 3) is True
        assert _should_retry(500, 2, 3) is True


class TestConstants:
    def test_default_timeout(self):
        assert DEFAULT_TIMEOUT == 30

    def test_default_max_retries(self):
        assert DEFAULT_MAX_RETRIES == 3

    def test_retryable_status_set(self):
        assert 429 in RETRYABLE_STATUS
        assert 500 in RETRYABLE_STATUS
        assert 502 in RETRYABLE_STATUS
        assert 503 in RETRYABLE_STATUS
        assert 504 in RETRYABLE_STATUS
        assert 400 not in RETRYABLE_STATUS
        assert 200 not in RETRYABLE_STATUS

    def test_base_retry_delay(self):
        assert BASE_RETRY_DELAY == 1.0
