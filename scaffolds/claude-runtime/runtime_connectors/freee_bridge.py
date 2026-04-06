"""Freee API read-only wrapper for three-way matching workflow.

This module provides a read-only interface to the freee accounting API.
All write operations (POST, PUT, DELETE) are explicitly prohibited.
"""

from __future__ import annotations

import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

FREEE_API_BASE_URL = "https://api.freee.co.jp"


class FreeeAPIError(RuntimeError):
    """Raised when the freee API returns an error or invalid response."""


class FreeeAuthError(FreeeAPIError):
    """Raised when authentication fails or token is missing."""


class FreeeReadOnlyViolationError(FreeeAPIError):
    """Raised when a write operation is attempted."""


def _make_request(
    method: str,
    endpoint: str,
    access_token: str,
    base_url: str = FREEE_API_BASE_URL,
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Make an HTTP request to the freee API.

    Args:
        method: HTTP method (only GET is allowed).
        endpoint: API endpoint path.
        access_token: OAuth2 access token.
        base_url: API base URL.
        params: Query parameters.

    Returns:
        Parsed JSON response.

    Raises:
        FreeeReadOnlyViolationError: If method is not GET.
        FreeeAuthError: If access token is missing.
        FreeeAPIError: If the request fails.
    """
    if method.upper() != "GET":
        raise FreeeReadOnlyViolationError(f"Write operation '{method}' is not allowed. This bridge is read-only.")

    if not access_token:
        raise FreeeAuthError("FREEE_ACCESS_TOKEN environment variable is not set")

    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    if params:
        query_string = "&".join(f"{k}={v}" for k, v in params.items() if v is not None)
        if query_string:
            url = f"{url}?{query_string}"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
    }

    try:
        from urllib import error, request
        import json

        req = request.Request(url, headers=headers, method=method)
        timeout = int(os.getenv("FREEE_API_TIMEOUT", "30"))

        with request.urlopen(req, timeout=timeout) as response:
            body = response.read().decode("utf-8")
            if not body:
                return {}
            return json.loads(body)

    except error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="ignore")
        if exc.code == 401:
            raise FreeeAuthError(f"Authentication failed: {details}") from exc
        if exc.code == 403:
            raise FreeeAuthError(f"Access forbidden: {details}") from exc
        raise FreeeAPIError(f"HTTP {exc.code} calling {endpoint}: {details}") from exc
    except Exception as exc:
        raise FreeeAPIError(f"Request failed for {endpoint}: {exc}") from exc


class FreeeBridge:
    """Read-only wrapper for freee API operations.

    This class provides safe, read-only access to freee accounting data.
    All write operations are explicitly blocked.

    Attributes:
        access_token: OAuth2 access token for authentication.
        base_url: freee API base URL.
        company_id: Default company ID for queries.
    """

    def __init__(
        self,
        access_token: str | None = None,
        base_url: str = FREEE_API_BASE_URL,
        company_id: int | str | None = None,
    ):
        """Initialize the FreeeBridge.

        Args:
            access_token: OAuth2 access token. If not provided, reads from
                FREEE_ACCESS_TOKEN environment variable.
            base_url: freee API base URL.
            company_id: Default company ID for queries.
        """
        self.access_token = access_token or os.getenv("FREEE_ACCESS_TOKEN", "")
        self.base_url = base_url
        self.company_id = company_id or os.getenv("FREEE_COMPANY_ID", "")

        if not self.access_token:
            logger.warning("FREEE_ACCESS_TOKEN is not set. API calls will fail until configured.")

    def _get_company_id_param(self, company_id: int | str | None = None) -> dict[str, Any]:
        """Get company_id parameter for API requests.

        Args:
            company_id: Optional company ID override.

        Returns:
            Dictionary with company_id parameter if available.
        """
        cid = company_id or self.company_id
        if cid:
            return {"company_id": int(cid)}
        return {}

    def get_companies(self) -> list[dict[str, Any]]:
        """Get list of accessible companies (事業所一覧取得).

        Returns:
            List of company dictionaries containing company information.

        Raises:
            FreeeAPIError: If the API request fails.
        """
        logger.info("Fetching companies list")

        try:
            response = _make_request(
                method="GET",
                endpoint="/api/1/users/me/companies",
                access_token=self.access_token,
                base_url=self.base_url,
            )

            companies = response.get("companies", [])
            logger.info(f"Retrieved {len(companies)} companies")
            return companies

        except FreeeAPIError:
            raise
        except Exception as exc:
            raise FreeeAPIError(f"Failed to fetch companies: {exc}") from exc

    def get_deals(
        self,
        limit: int | None = None,
        offset: int | None = None,
        company_id: int | str | None = None,
        **filters: Any,
    ) -> dict[str, Any]:
        """Get list of deals (取引一覧取得) with pagination support.

        Args:
            limit: Maximum number of results to return (max 5000).
            offset: Number of results to skip for pagination.
            company_id: Company ID override.
            **filters: Additional query parameters (start_issue_date, end_issue_date,
                partner_id, account_item_id, etc.).

        Returns:
            Dictionary containing:
                - deals: List of deal dictionaries
                - meta: Pagination metadata (total_count, limit, offset)

        Raises:
            FreeeAPIError: If the API request fails.
        """
        params: dict[str, Any] = {}
        params.update(self._get_company_id_param(company_id))

        if limit is not None:
            params["limit"] = min(limit, 5000)
        if offset is not None:
            params["offset"] = offset

        for key, value in filters.items():
            if value is not None:
                params[key] = value

        logger.info(f"Fetching deals with params: limit={limit}, offset={offset}")

        try:
            response = _make_request(
                method="GET",
                endpoint="/api/1/deals",
                access_token=self.access_token,
                base_url=self.base_url,
                params=params,
            )

            deals = response.get("deals", [])
            meta = {
                "total_count": response.get("total_count", len(deals)),
                "limit": limit,
                "offset": offset,
            }

            logger.info(f"Retrieved {len(deals)} deals (total: {meta['total_count']})")
            return {"deals": deals, "meta": meta}

        except FreeeAPIError:
            raise
        except Exception as exc:
            raise FreeeAPIError(f"Failed to fetch deals: {exc}") from exc

    def get_partners(
        self,
        limit: int | None = None,
        offset: int | None = None,
        company_id: int | str | None = None,
        **filters: Any,
    ) -> dict[str, Any]:
        """Get list of partners (取引先一覧取得) with pagination support.

        Args:
            limit: Maximum number of results to return (max 5000).
            offset: Number of results to skip for pagination.
            company_id: Company ID override.
            **filters: Additional query parameters (partner_name, partner_code, etc.).

        Returns:
            Dictionary containing:
                - partners: List of partner dictionaries
                - meta: Pagination metadata (total_count, limit, offset)

        Raises:
            FreeeAPIError: If the API request fails.
        """
        params: dict[str, Any] = {}
        params.update(self._get_company_id_param(company_id))

        if limit is not None:
            params["limit"] = min(limit, 5000)
        if offset is not None:
            params["offset"] = offset

        for key, value in filters.items():
            if value is not None:
                params[key] = value

        logger.info(f"Fetching partners with params: limit={limit}, offset={offset}")

        try:
            response = _make_request(
                method="GET",
                endpoint="/api/1/partners",
                access_token=self.access_token,
                base_url=self.base_url,
                params=params,
            )

            partners = response.get("partners", [])
            meta = {
                "total_count": response.get("total_count", len(partners)),
                "limit": limit,
                "offset": offset,
            }

            logger.info(f"Retrieved {len(partners)} partners (total: {meta['total_count']})")
            return {"partners": partners, "meta": meta}

        except FreeeAPIError:
            raise
        except Exception as exc:
            raise FreeeAPIError(f"Failed to fetch partners: {exc}") from exc

    def get_all_deals(
        self,
        company_id: int | str | None = None,
        page_size: int = 1000,
        **filters: Any,
    ) -> list[dict[str, Any]]:
        """Fetch all deals with automatic pagination.

        This method automatically handles pagination to retrieve all deals.

        Args:
            company_id: Company ID override.
            page_size: Number of results per API call.
            **filters: Additional query parameters.

        Returns:
            List of all deal dictionaries.

        Raises:
            FreeeAPIError: If any API request fails.
        """
        all_deals: list[dict[str, Any]] = []
        offset = 0

        while True:
            result = self.get_deals(
                limit=page_size,
                offset=offset,
                company_id=company_id,
                **filters,
            )

            deals = result.get("deals", [])
            all_deals.extend(deals)

            total_count = result.get("meta", {}).get("total_count", 0)
            if len(all_deals) >= total_count or len(deals) < page_size:
                break

            offset += page_size
            logger.info(f"Pagination progress: {len(all_deals)}/{total_count} deals")

        logger.info(f"Retrieved all {len(all_deals)} deals")
        return all_deals

    def get_all_partners(
        self,
        company_id: int | str | None = None,
        page_size: int = 1000,
        **filters: Any,
    ) -> list[dict[str, Any]]:
        """Fetch all partners with automatic pagination.

        This method automatically handles pagination to retrieve all partners.

        Args:
            company_id: Company ID override.
            page_size: Number of results per API call.
            **filters: Additional query parameters.

        Returns:
            List of all partner dictionaries.

        Raises:
            FreeeAPIError: If any API request fails.
        """
        all_partners: list[dict[str, Any]] = []
        offset = 0

        while True:
            result = self.get_partners(
                limit=page_size,
                offset=offset,
                company_id=company_id,
                **filters,
            )

            partners = result.get("partners", [])
            all_partners.extend(partners)

            total_count = result.get("meta", {}).get("total_count", 0)
            if len(all_partners) >= total_count or len(partners) < page_size:
                break

            offset += page_size
            logger.info(f"Pagination progress: {len(all_partners)}/{total_count} partners")

        logger.info(f"Retrieved all {len(all_partners)} partners")
        return all_partners
