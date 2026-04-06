"""Header-level three-way matching service."""

from __future__ import annotations

from collections import defaultdict

from ..models import BaseDocument, DocumentBundle, MatchResult
from ..normalizers import normalize_vendor_name
from .key_builder import fallback_key, primary_key


class ThreeWayMatchService:
    def bundle_documents(self, documents: list[BaseDocument]) -> dict[str, DocumentBundle]:
        bundles: dict[str, DocumentBundle] = defaultdict(DocumentBundle)
        for document in documents:
            key = primary_key(document) or fallback_key(document)
            bundle = bundles[key]
            if document.document_type == "purchase_order":
                bundle.purchase_order = document
            elif document.document_type == "delivery_note":
                bundle.delivery_note = document
            elif document.document_type == "invoice":
                bundle.invoice = document
        return dict(bundles)

    def evaluate_bundle(self, bundle_key: str, bundle: DocumentBundle) -> MatchResult:
        reasons: list[str] = []
        matched_by: list[str] = []
        confidence = 0.0

        po = bundle.purchase_order
        dn = bundle.delivery_note
        inv = bundle.invoice

        if po and po.purchase_request_no:
            matched_by.append("purchase_request_no")
            confidence += 0.4
        elif po and po.reference_number:
            matched_by.append("reference_number")
            confidence += 0.3

        if po and inv and normalize_vendor_name(po.vendor_name) == normalize_vendor_name(inv.vendor_name):
            matched_by.append("vendor_name")
            confidence += 0.2
        elif po and inv:
            reasons.append("vendor_name_mismatch")

        if po and inv and po.total_amount == inv.total_amount:
            matched_by.append("total_amount")
            confidence += 0.2
        elif po and inv:
            reasons.append("amount_mismatch")

        if po and not dn:
            reasons.append("missing_delivery_note")
            return MatchResult(
                bundle_key,
                "needs_review_missing_delivery",
                confidence,
                reasons,
                matched_by,
                po,
                dn,
                inv,
            )
        if po and not inv:
            reasons.append("missing_invoice")
            return MatchResult(bundle_key, "needs_review_missing_invoice", confidence, reasons, matched_by, po, dn, inv)
        if not po and (dn or inv):
            reasons.append("missing_purchase_order")
            return MatchResult(bundle_key, "needs_review_missing_order", confidence, reasons, matched_by, po, dn, inv)
        if po and dn and inv and po.total_amount == inv.total_amount:
            return MatchResult(bundle_key, "matched", min(confidence + 0.2, 1.0), reasons, matched_by, po, dn, inv)
        return MatchResult(bundle_key, "partial_match", confidence, reasons, matched_by, po, dn, inv)

    def run(self, documents: list[BaseDocument]) -> list[MatchResult]:
        bundles = self.bundle_documents(documents)
        return [self.evaluate_bundle(key, bundle) for key, bundle in sorted(bundles.items())]
