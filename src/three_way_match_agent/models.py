"""Domain models for header-level three-way matching."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Literal

DocumentType = Literal["purchase_order", "delivery_note", "invoice"]
MatchStatus = Literal[
    "matched",
    "partial_match",
    "unmatched",
    "needs_review_quantity",
    "needs_review_price",
    "needs_review_missing_delivery",
    "needs_review_missing_invoice",
    "needs_review_missing_order",
]


@dataclass(slots=True)
class LineItem:
    name: str
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    amount: Decimal | None = None
    sku: str | None = None


@dataclass(slots=True)
class BaseDocument:
    source_system: str
    source_id: str
    document_type: DocumentType
    reference_number: str | None
    purchase_request_no: str | None
    vendor_name: str
    total_amount: Decimal
    currency: str = "JPY"
    issue_date: str | None = None
    due_date: str | None = None
    notes: str | None = None
    line_items: list[LineItem] = field(default_factory=list)
    raw_payload: dict = field(default_factory=dict)


@dataclass(slots=True)
class DocumentBundle:
    purchase_order: BaseDocument | None = None
    delivery_note: BaseDocument | None = None
    invoice: BaseDocument | None = None


@dataclass(slots=True)
class MatchResult:
    bundle_key: str
    status: MatchStatus
    confidence: float
    reasons: list[str]
    matched_by: list[str]
    purchase_order: BaseDocument | None = None
    delivery_note: BaseDocument | None = None
    invoice: BaseDocument | None = None
