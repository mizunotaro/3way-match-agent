"""Normalization utilities for messy real-world business documents."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

CORP_PATTERNS = [
    r"株式会社",
    r"有限会社",
    r"合同会社",
    r"Inc\.?",
    r"Co\.,?\s*Ltd\.?",
    r"Corporation",
]



def normalize_vendor_name(name: str) -> str:
    normalized = name.strip()
    for pattern in CORP_PATTERNS:
        normalized = re.sub(pattern, "", normalized, flags=re.IGNORECASE)
    normalized = re.sub(r"[\s　]+", " ", normalized)
    normalized = normalized.strip(" .,_-")
    return normalized.lower()



def normalize_reference(value: str | None) -> str | None:
    if not value:
        return None
    compact = re.sub(r"[^A-Za-z0-9]", "", value)
    return compact.lower() or None



def parse_amount(value: str | int | float | Decimal) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, (int, float)):
        return Decimal(str(value))
    text = str(value).replace(",", "").replace("¥", "").strip()
    try:
        return Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid amount: {value}") from exc
