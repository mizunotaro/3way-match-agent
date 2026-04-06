"""Small stdlib HTTP helper with retry/backoff support."""

from __future__ import annotations

import json
import time
from typing import Any
from urllib import error, request

from ..exceptions import ExternalAPIError

DEFAULT_TIMEOUT = 30
DEFAULT_MAX_RETRIES = 3
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
BASE_RETRY_DELAY = 1.0


def _should_retry(status_code: int, attempt: int, max_retries: int) -> bool:
    return status_code in RETRYABLE_STATUS and attempt < max_retries


def json_request(
    method: str,
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any] | None = None,
    timeout: int = DEFAULT_TIMEOUT,
    max_retries: int = DEFAULT_MAX_RETRIES,
) -> dict[str, Any]:
    data = None
    request_headers = {"Content-Type": "application/json", **headers}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    req = request.Request(url, data=data, headers=request_headers, method=method)
    delay = BASE_RETRY_DELAY
    last_error = None
    for attempt in range(max_retries):
        try:
            with request.urlopen(req, timeout=timeout) as response:
                body = response.read().decode("utf-8")
                if not body:
                    return {}
                return json.loads(body)
        except error.HTTPError as exc:
            last_error = exc
            if _should_retry(exc.code, attempt, max_retries):
                time.sleep(delay)
                delay *= 2
                continue
            details = exc.read().decode("utf-8", errors="ignore")
            raise ExternalAPIError(f"HTTP {exc.code} calling {url}: {details}") from exc
        except error.URLError as exc:
            last_error = exc
            if attempt < max_retries - 1:
                time.sleep(delay)
                delay *= 2
                continue
            raise ExternalAPIError(f"Network error calling {url}: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise ExternalAPIError(f"JSON decode error from {url}: {exc}") from exc
    raise ExternalAPIError(f"Max retries ({max_retries}) exceeded calling {url}: {last_error}")
