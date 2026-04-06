"""freee API client with pagination and error handling."""

from __future__ import annotations

import logging
from typing import Any
from urllib.parse import urlencode

from ..config import FreeeConfig
from ..exceptions import (
    FreeeAPIError,
    FreeeNotFoundError,
    FreeeRateLimitError,
)
from .http_utils import json_request

logger = logging.getLogger(__name__)

DEFAULT_PAGE_SIZE = 100


class FreeeClient:
    def __init__(self, config: FreeeConfig) -> None:
        self._config = config
        logger.debug("FreeeClient initialized with base_url=%s", config.base_url)

    @property
    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._config.access_token}"}

    def _build_url(self, endpoint: str, params: dict[str, Any] | None = None) -> str:
        query_params = {"company_id": self._config.company_id}
        if params:
            query_params.update(params)
        query = urlencode(query_params)
        return f"{self._config.base_url}{endpoint}?{query}"

    def _handle_api_error(self, error: Exception, url: str) -> None:
        logger.error("API error occurred: %s, url=%s", error, url)
        error_str = str(error)
        if "HTTP 429" in error_str:
            raise FreeeRateLimitError(f"Rate limit exceeded: {error}") from error
        if "HTTP 404" in error_str:
            raise FreeeNotFoundError(f"Resource not found: {error}") from error
        raise FreeeAPIError(f"API error: {error}") from error

    def get_deals(self, limit: int = DEFAULT_PAGE_SIZE, offset: int = 0) -> dict[str, Any]:
        logger.debug("Fetching deals: limit=%d, offset=%d", limit, offset)
        url = self._build_url("/api/1/deals", {"limit": limit, "offset": offset})
        try:
            result = json_request("GET", url, self._headers)
            logger.debug("Retrieved %d deals", len(result.get("deals", [])))
            return result
        except Exception as e:
            self._handle_api_error(e, url)
            raise

    def get_partners(self, limit: int = DEFAULT_PAGE_SIZE, offset: int = 0) -> dict[str, Any]:
        logger.debug("Fetching partners: limit=%d, offset=%d", limit, offset)
        url = self._build_url("/api/1/partners", {"limit": limit, "offset": offset})
        try:
            result = json_request("GET", url, self._headers)
            logger.debug("Retrieved %d partners", len(result.get("partners", [])))
            return result
        except Exception as e:
            self._handle_api_error(e, url)
            raise

    def get_all_deals(self, page_size: int = DEFAULT_PAGE_SIZE) -> list[dict[str, Any]]:
        logger.info("Fetching all deals with page_size=%d", page_size)
        all_deals: list[dict[str, Any]] = []
        offset = 0
        while True:
            response = self.get_deals(limit=page_size, offset=offset)
            deals = response.get("deals", [])
            all_deals.extend(deals)
            logger.debug("Fetched %d deals (total: %d)", len(deals), len(all_deals))
            if len(deals) < page_size:
                break
            offset += page_size
        logger.info("Total deals retrieved: %d", len(all_deals))
        return all_deals

    def get_all_partners(self, page_size: int = DEFAULT_PAGE_SIZE) -> list[dict[str, Any]]:
        logger.info("Fetching all partners with page_size=%d", page_size)
        all_partners: list[dict[str, Any]] = []
        offset = 0
        while True:
            response = self.get_partners(limit=page_size, offset=offset)
            partners = response.get("partners", [])
            all_partners.extend(partners)
            logger.debug("Fetched %d partners (total: %d)", len(partners), len(all_partners))
            if len(partners) < page_size:
                break
            offset += page_size
        logger.info("Total partners retrieved: %d", len(all_partners))
        return all_partners

    def get_companies(self) -> dict[str, Any]:
        logger.debug("Fetching companies")
        url = self._build_url("/api/1/companies")
        try:
            result = json_request("GET", url, self._headers)
            logger.debug("Retrieved companies data")
            return result
        except Exception as e:
            self._handle_api_error(e, url)
            raise
