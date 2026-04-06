"""Kintone API read-only wrapper for three-way matching runtime."""

from __future__ import annotations

import logging
import os
from typing import Any

import sys

sys.path.insert(0, str(__file__).rsplit("scaffolds", 1)[0] + "src")

from three_way_match_agent.adapters.http_utils import json_request
from three_way_match_agent.exceptions import ExternalAPIError

logger = logging.getLogger(__name__)


class KintoneError(Exception):
    pass


class KintoneReadOnlyError(KintoneError):
    pass


class KintoneQueryBuilder:
    def __init__(self) -> None:
        self._conditions: list[str] = []
        self._order_by: str = ""
        self._limit: int | None = None
        self._offset: int | None = None

    def where(self, field: str, operator: str, value: Any) -> KintoneQueryBuilder:
        condition = self._build_condition(field, operator, value)
        self._conditions.append(condition)
        return self

    def and_where(self, field: str, operator: str, value: Any) -> KintoneQueryBuilder:
        return self.where(field, operator, value)

    def or_where(self, field: str, operator: str, value: Any) -> KintoneQueryBuilder:
        condition = self._build_condition(field, operator, value)
        if self._conditions:
            last_condition = self._conditions.pop()
            self._conditions.append(f"({last_condition} or {condition})")
        else:
            self._conditions.append(condition)
        return self

    def _build_condition(self, field: str, operator: str, value: Any) -> str:
        if isinstance(value, str):
            escaped_value = value.replace("\\", "\\\\").replace('"', '\\"')
            return f'{field} {operator} "{escaped_value}"'
        elif isinstance(value, (int, float)):
            return f"{field} {operator} {value}"
        elif value is None:
            return f"{field} {operator} null"
        else:
            return f'{field} {operator} "{value}"'

    def order_by(self, field: str, descending: bool = False) -> KintoneQueryBuilder:
        direction = " desc" if descending else ""
        self._order_by = f" order by {field}{direction}"
        return self

    def limit(self, count: int) -> KintoneQueryBuilder:
        self._limit = count
        return self

    def offset(self, count: int) -> KintoneQueryBuilder:
        self._offset = count
        return self

    def in_list(self, field: str, values: list[Any]) -> KintoneQueryBuilder:
        if not values:
            return self
        formatted_values = []
        for v in values:
            if isinstance(v, str):
                escaped = v.replace("\\", "\\\\").replace('"', '\\"')
                formatted_values.append(f'"{escaped}"')
            elif isinstance(v, (int, float)):
                formatted_values.append(str(v))
            else:
                formatted_values.append(f'"{v}"')
        condition = f"{field} in ({', '.join(formatted_values)})"
        self._conditions.append(condition)
        return self

    def like(self, field: str, pattern: str) -> KintoneQueryBuilder:
        escaped_pattern = pattern.replace("\\", "\\\\").replace('"', '\\"')
        self._conditions.append(f'{field} like "{escaped_pattern}"')
        return self

    def build(self) -> str:
        query_parts = []
        if self._conditions:
            query_parts.append(" and ".join(self._conditions))
        if self._order_by:
            query_parts.append(self._order_by)
        if self._limit is not None:
            query_parts.append(f" limit {self._limit}")
        if self._offset is not None:
            query_parts.append(f" offset {self._offset}")
        return "".join(query_parts)

    def reset(self) -> None:
        self._conditions = []
        self._order_by = ""
        self._limit = None
        self._offset = None


class KintoneBridge:
    READ_ONLY_METHODS = {"GET"}

    def __init__(
        self,
        base_url: str | None = None,
        app_id: str | None = None,
        api_token: str | None = None,
        timeout: int = 30,
        max_retries: int = 3,
    ) -> None:
        self.base_url = (base_url or os.environ.get("KINTONE_BASE_URL", "")).rstrip("/")
        self.app_id = app_id or os.environ.get("KINTONE_APP_ID", "")
        self.api_token = api_token or os.environ.get("KINTONE_API_TOKEN", "")
        self.timeout = timeout
        self.max_retries = max_retries

        if not self.base_url:
            raise KintoneError("KINTONE_BASE_URL is required")
        if not self.app_id:
            raise KintoneError("KINTONE_APP_ID is required")
        if not self.api_token:
            raise KintoneError("KINTONE_API_TOKEN is required")

        logger.info(f"KintoneBridge initialized for app {self.app_id}")

    def _get_headers(self) -> dict[str, str]:
        return {"X-Cybozu-API-Token": self.api_token}

    def _build_url(self, endpoint: str) -> str:
        return f"{self.base_url}{endpoint}"

    def _validate_read_only(self, method: str) -> None:
        if method.upper() not in self.READ_ONLY_METHODS:
            raise KintoneReadOnlyError(f"Write operation '{method}' is not allowed. This bridge is read-only.")

    def get_record(self, record_id: int) -> dict[str, Any]:
        if not isinstance(record_id, int) or record_id <= 0:
            raise KintoneError(f"Invalid record_id: {record_id}")

        url = self._build_url(f"/k/v1/record.json")
        params = f"?app={self.app_id}&id={record_id}"
        full_url = url + params

        logger.debug(f"Fetching record {record_id} from app {self.app_id}")

        try:
            response = json_request(
                method="GET",
                url=full_url,
                headers=self._get_headers(),
                timeout=self.timeout,
                max_retries=self.max_retries,
            )
            record = response.get("record", {})
            logger.info(f"Successfully retrieved record {record_id}")
            return record
        except ExternalAPIError as exc:
            logger.error(f"Failed to get record {record_id}: {exc}")
            raise KintoneError(f"Failed to get record {record_id}: {exc}") from exc

    def get_records(
        self,
        query: str | None = None,
        limit: int = 100,
        offset: int = 0,
        fields: list[str] | None = None,
    ) -> dict[str, Any]:
        if limit < 1 or limit > 500:
            raise KintoneError(f"limit must be between 1 and 500, got {limit}")
        if offset < 0:
            raise KintoneError(f"offset must be non-negative, got {offset}")

        url = self._build_url("/k/v1/records.json")
        params = [f"app={self.app_id}"]

        if query:
            params.append(f"query={query}")
        if fields:
            fields_str = ",".join(fields)
            params.append(f"fields={fields_str}")

        full_url = f"{url}?{'&'.join(params)}"

        logger.debug(f"Fetching records from app {self.app_id} (limit={limit}, offset={offset})")

        all_records: list[dict[str, Any]] = []
        current_offset = offset
        total_count = 0

        try:
            while True:
                paginated_url = f"{full_url}&offset={current_offset}"
                response = json_request(
                    method="GET",
                    url=paginated_url,
                    headers=self._get_headers(),
                    timeout=self.timeout,
                    max_retries=self.max_retries,
                )

                records = response.get("records", [])
                if not records:
                    break

                all_records.extend(records)
                total_count = response.get("totalCount", len(all_records))

                if len(records) < limit:
                    break

                current_offset += len(records)

                if len(all_records) >= limit * 10:
                    logger.warning(f"Large result set detected: {len(all_records)} records")
                    break

            logger.info(f"Retrieved {len(all_records)} records from app {self.app_id}")

            return {
                "records": all_records,
                "totalCount": total_count,
            }
        except ExternalAPIError as exc:
            logger.error(f"Failed to get records: {exc}")
            raise KintoneError(f"Failed to get records: {exc}") from exc

    def get_app_info(self) -> dict[str, Any]:
        url = self._build_url("/k/v1/app.json")
        full_url = f"{url}?id={self.app_id}"

        logger.debug(f"Fetching app info for app {self.app_id}")

        try:
            response = json_request(
                method="GET",
                url=full_url,
                headers=self._get_headers(),
                timeout=self.timeout,
                max_retries=self.max_retries,
            )
            logger.info(f"Successfully retrieved app info for app {self.app_id}")
            return response
        except ExternalAPIError as exc:
            logger.error(f"Failed to get app info: {exc}")
            raise KintoneError(f"Failed to get app info: {exc}") from exc

    def get_form_fields(self) -> dict[str, Any]:
        url = self._build_url("/k/v1/form/fields.json")
        full_url = f"{url}?app={self.app_id}"

        logger.debug(f"Fetching form fields for app {self.app_id}")

        try:
            response = json_request(
                method="GET",
                url=full_url,
                headers=self._get_headers(),
                timeout=self.timeout,
                max_retries=self.max_retries,
            )
            logger.info(f"Successfully retrieved form fields for app {self.app_id}")
            return response
        except ExternalAPIError as exc:
            logger.error(f"Failed to get form fields: {exc}")
            raise KintoneError(f"Failed to get form fields: {exc}") from exc

    def query_builder(self) -> KintoneQueryBuilder:
        return KintoneQueryBuilder()

    def search_records(
        self,
        field: str,
        value: Any,
        operator: str = "=",
        limit: int = 100,
    ) -> dict[str, Any]:
        builder = self.query_builder()
        query = builder.where(field, operator, value).limit(limit).build()
        return self.get_records(query=query, limit=limit)

    def get_records_by_ids(self, record_ids: list[int]) -> dict[str, Any]:
        if not record_ids:
            return {"records": [], "totalCount": 0}

        builder = self.query_builder()
        query = builder.in_list("$id", record_ids).build()
        return self.get_records(query=query, limit=len(record_ids))
