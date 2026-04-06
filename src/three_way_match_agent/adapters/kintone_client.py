"""kintone REST API client with pagination and query builder support."""

from __future__ import annotations

import logging
from typing import Any

from ..config import KintoneConfig
from ..exceptions import (
    ExternalAPIError,
    KintoneAPIError,
    KintoneNotFoundError,
    KintoneRateLimitError,
)
from .http_utils import json_request

logger = logging.getLogger(__name__)

DEFAULT_PAGE_SIZE = 100
MAX_RECORDS_PER_REQUEST = 500


class KintoneQueryBuilder:
    """Builder for kintone query strings."""

    def __init__(self) -> None:
        self._conditions: list[str] = []
        self._order_by: str = ""
        self._limit_value: int | None = None
        self._offset_value: int | None = None

    def where(self, condition: str) -> KintoneQueryBuilder:
        """Add a WHERE condition (first condition, no AND/OR prefix)."""
        if self._conditions:
            self._conditions.append(f"and ({condition})")
        else:
            self._conditions.append(f"({condition})")
        logger.debug(f"Added where condition: {condition}")
        return self

    def and_where(self, condition: str) -> KintoneQueryBuilder:
        """Add an AND condition."""
        if self._conditions:
            self._conditions.append(f"and ({condition})")
        else:
            self._conditions.append(f"({condition})")
        logger.debug(f"Added and_where condition: {condition}")
        return self

    def or_where(self, condition: str) -> KintoneQueryBuilder:
        """Add an OR condition."""
        if self._conditions:
            self._conditions.append(f"or ({condition})")
        else:
            self._conditions.append(f"({condition})")
        logger.debug(f"Added or_where condition: {condition}")
        return self

    def order_by(self, field: str, descending: bool = False) -> KintoneQueryBuilder:
        """Set ORDER BY clause."""
        direction = "desc" if descending else "asc"
        self._order_by = f"order by {field} {direction}"
        logger.debug(f"Set order_by: {field} {direction}")
        return self

    def limit(self, value: int) -> KintoneQueryBuilder:
        """Set LIMIT value."""
        if value < 1:
            raise ValueError("Limit must be a positive integer")
        if value > MAX_RECORDS_PER_REQUEST:
            raise ValueError(f"Limit cannot exceed {MAX_RECORDS_PER_REQUEST}")
        self._limit_value = value
        logger.debug(f"Set limit: {value}")
        return self

    def offset(self, value: int) -> KintoneQueryBuilder:
        """Set OFFSET value."""
        if value < 0:
            raise ValueError("Offset must be a non-negative integer")
        self._offset_value = value
        logger.debug(f"Set offset: {value}")
        return self

    def build(self) -> str:
        """Build the final query string."""
        parts: list[str] = []
        if self._conditions:
            parts.append(" ".join(self._conditions))
        if self._order_by:
            parts.append(self._order_by)
        if self._limit_value is not None:
            parts.append(f"limit {self._limit_value}")
        if self._offset_value is not None:
            parts.append(f"offset {self._offset_value}")
        query = " ".join(parts)
        logger.debug(f"Built query: {query}")
        return query

    def reset(self) -> KintoneQueryBuilder:
        """Reset all conditions and clauses."""
        self._conditions = []
        self._order_by = ""
        self._limit_value = None
        self._offset_value = None
        logger.debug("Query builder reset")
        return self


class KintoneClient:
    """Client for interacting with kintone REST API."""

    def __init__(self, config: KintoneConfig) -> None:
        self._config = config
        logger.info(f"KintoneClient initialized for app_id={config.app_id}")

    @property
    def _headers(self) -> dict[str, str]:
        return {"X-Cybozu-API-Token": self._config.api_token}

    def _build_url(self, endpoint: str, params: dict[str, Any] | None = None) -> str:
        """Build URL with query parameters."""
        from urllib.parse import urlencode

        base = f"{self._config.base_url}{endpoint}"
        if params:
            filtered = {k: v for k, v in params.items() if v is not None}
            if filtered:
                return f"{base}?{urlencode(filtered)}"
        return base

    def _handle_api_error(self, error: Exception, url: str) -> None:
        """Handle API errors and raise appropriate exceptions."""
        error_str = str(error).lower()
        if isinstance(error, ExternalAPIError):
            if "429" in error_str or "rate" in error_str:
                logger.error(f"Rate limit exceeded for {url}")
                raise KintoneRateLimitError(f"Rate limit exceeded: {error}") from error
            if "404" in error_str or "not found" in error_str:
                logger.error(f"Resource not found: {url}")
                raise KintoneNotFoundError(f"Resource not found: {url}") from error
            raise KintoneAPIError(f"API error: {error}") from error
        raise error

    def get_record(self, record_id: str) -> dict[str, Any]:
        """Get a single record by ID."""
        logger.info(f"Fetching record id={record_id}")
        url = self._build_url("/k/v1/record.json", {"app": self._config.app_id, "id": record_id})
        try:
            result = json_request("GET", url, self._headers)
            logger.debug(f"Retrieved record id={record_id}")
            return result
        except Exception as e:
            self._handle_api_error(e, url)

    def get_records(
        self,
        query: str | KintoneQueryBuilder = "",
        limit: int | None = None,
        offset: int | None = None,
        fields: list[str] | None = None,
    ) -> dict[str, Any]:
        """Get records with pagination support.

        Args:
            query: Query string or KintoneQueryBuilder instance
            limit: Maximum number of records to return (max 500)
            offset: Number of records to skip
            fields: List of field codes to include

        Returns:
            dict with 'records' key containing list of records
        """
        if isinstance(query, KintoneQueryBuilder):
            query_str = query.build()
        else:
            query_str = query

        params: dict[str, Any] = {"app": self._config.app_id}
        if query_str:
            params["query"] = query_str
        if fields:
            params["fields"] = fields

        effective_limit = limit or DEFAULT_PAGE_SIZE
        if effective_limit > MAX_RECORDS_PER_REQUEST:
            effective_limit = MAX_RECORDS_PER_REQUEST

        if "limit" not in params.get("query", "") and limit:
            params["query"] = f"{params.get('query', '')} limit {effective_limit}".strip()
        if "offset" not in params.get("query", "") and offset:
            params["query"] = f"{params.get('query', '')} offset {offset}".strip()

        url = self._build_url("/k/v1/records.json", params)
        logger.info(f"Fetching records with query: {params.get('query', '')}")

        try:
            result = json_request("GET", url, self._headers)
            record_count = len(result.get("records", []))
            logger.info(f"Retrieved {record_count} records")
            return result
        except Exception as e:
            self._handle_api_error(e, url)

    def get_all_records(
        self,
        query: str | KintoneQueryBuilder = "",
        fields: list[str] | None = None,
        page_size: int = DEFAULT_PAGE_SIZE,
    ) -> list[dict[str, Any]]:
        """Get all records with automatic pagination.

        Args:
            query: Query string or KintoneQueryBuilder instance
            fields: List of field codes to include
            page_size: Number of records per request (default 100)

        Returns:
            List of all matching records
        """
        if isinstance(query, KintoneQueryBuilder):
            base_query = query.reset()
            base_query._conditions = query._conditions.copy()
            base_query._order_by = query._order_by
        else:
            base_query = KintoneQueryBuilder()
            if query:
                base_query.where(query)

        all_records: list[dict[str, Any]] = []
        offset = 0
        total_fetched = 0

        logger.info("Starting paginated record fetch")

        while True:
            current_query = base_query.reset()
            current_query._conditions = base_query._conditions.copy()
            current_query._order_by = base_query._order_by
            current_query.limit(page_size).offset(offset)

            response = self.get_records(query=current_query, fields=fields)
            records = response.get("records", [])

            if not records:
                logger.debug(f"No more records at offset {offset}")
                break

            all_records.extend(records)
            total_fetched += len(records)
            logger.debug(f"Fetched {len(records)} records, total: {total_fetched}")

            if len(records) < page_size:
                logger.debug("Last page reached (fewer records than page size)")
                break

            offset += page_size

        logger.info(f"Completed paginated fetch: {total_fetched} total records")
        return all_records

    def update_record(self, record_id: str, fields: dict[str, Any]) -> dict[str, Any]:
        """Update a single record."""
        logger.info(f"Updating record id={record_id}")
        url = self._build_url("/k/v1/record.json")
        payload = {"app": self._config.app_id, "id": record_id, "record": fields}

        try:
            result = json_request("PUT", url, self._headers, payload)
            logger.info(f"Successfully updated record id={record_id}")
            return result
        except Exception as e:
            self._handle_api_error(e, url)

    def create_record(self, fields: dict[str, Any]) -> dict[str, Any]:
        """Create a new record."""
        logger.info("Creating new record")
        url = self._build_url("/k/v1/record.json")
        payload = {"app": self._config.app_id, "record": fields}

        try:
            result = json_request("POST", url, self._headers, payload)
            record_id = result.get("id")
            logger.info(f"Successfully created record id={record_id}")
            return result
        except Exception as e:
            self._handle_api_error(e, url)

    def delete_records(self, record_ids: list[str]) -> dict[str, Any]:
        """Delete multiple records."""
        if not record_ids:
            logger.warning("No record IDs provided for deletion")
            return {}

        logger.info(f"Deleting {len(record_ids)} records")
        url = self._build_url("/k/v1/records.json")
        payload = {"app": self._config.app_id, "ids": record_ids}

        try:
            result = json_request("DELETE", url, self._headers, payload)
            logger.info(f"Successfully deleted {len(record_ids)} records")
            return result
        except Exception as e:
            self._handle_api_error(e, url)

    def query_builder(self) -> KintoneQueryBuilder:
        """Create a new query builder instance."""
        return KintoneQueryBuilder()
