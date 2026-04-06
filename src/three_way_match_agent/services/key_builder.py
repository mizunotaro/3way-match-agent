"""Build stable bundle keys and candidate keys for matching."""

from __future__ import annotations

from ..models import BaseDocument
from ..normalizers import normalize_reference, normalize_vendor_name


def primary_key(document: BaseDocument) -> str | None:
    if document.purchase_request_no:
        return f"pr:{normalize_reference(document.purchase_request_no)}"
    if document.reference_number:
        return f"ref:{normalize_reference(document.reference_number)}"
    return None



def fallback_key(document: BaseDocument) -> str:
    vendor = normalize_vendor_name(document.vendor_name)
    amount = str(document.total_amount.quantize(document.total_amount))
    issue_date = document.issue_date or "unknown-date"
    return f"vendor:{vendor}|amount:{amount}|date:{issue_date}"
