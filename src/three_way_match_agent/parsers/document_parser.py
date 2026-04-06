"""Convert structured evidence payloads into domain models."""

from __future__ import annotations

from typing import Iterable

from ..models import BaseDocument, LineItem
from ..normalizers import parse_amount


def parse_document(payload: dict) -> BaseDocument:
    items: list[LineItem] = []
    for item in payload.get("line_items", []):
        items.append(
            LineItem(
                name=item["name"],
                quantity=parse_amount(item["quantity"]) if item.get("quantity") is not None else None,
                unit_price=parse_amount(item["unit_price"]) if item.get("unit_price") is not None else None,
                amount=parse_amount(item["amount"]) if item.get("amount") is not None else None,
                sku=item.get("sku"),
            )
        )
    return BaseDocument(
        source_system=payload["source_system"],
        source_id=payload["source_id"],
        document_type=payload["document_type"],
        reference_number=payload.get("reference_number"),
        purchase_request_no=payload.get("purchase_request_no"),
        vendor_name=payload["vendor_name"],
        total_amount=parse_amount(payload["total_amount"]),
        currency=payload.get("currency", "JPY"),
        issue_date=payload.get("issue_date"),
        due_date=payload.get("due_date"),
        notes=payload.get("notes"),
        line_items=items,
        raw_payload=payload,
    )



def parse_documents(payloads: Iterable[dict]) -> list[BaseDocument]:
    return [parse_document(payload) for payload in payloads]
