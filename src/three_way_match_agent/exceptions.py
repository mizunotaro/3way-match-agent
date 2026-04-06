"""Custom exceptions for the three-way match agent."""


class ThreeWayMatchError(RuntimeError):
    """Base exception for all three-way match agent errors."""


class ConfigurationError(ThreeWayMatchError):
    """Raised when required configuration is missing or invalid."""


class ExternalAPIError(ThreeWayMatchError):
    """Raised when an external system returns an unexpected response."""


class FreeeAPIError(ExternalAPIError):
    """Base exception for freee API errors."""


class FreeeRateLimitError(FreeeAPIError):
    """Raised when freee API returns a 429 rate limit error."""


class FreeeNotFoundError(FreeeAPIError):
    """Raised when freee API returns a 404 not found error."""


class KintoneAPIError(ExternalAPIError):
    """Base exception for kintone API errors."""


class KintoneRateLimitError(KintoneAPIError):
    """Raised when kintone API returns a rate limit error."""


class KintoneNotFoundError(KintoneAPIError):
    """Raised when kintone API returns a 404 not found error."""


class RateLimitError(ExternalAPIError):
    """Raised when a generic rate limit is exceeded."""


class APIConnectionError(ExternalAPIError):
    """Raised when unable to connect to an external API."""
