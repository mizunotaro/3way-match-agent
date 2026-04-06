import json
from pathlib import Path

from three_way_match_agent.parsers.document_parser import parse_documents
from three_way_match_agent.services.three_way_match import ThreeWayMatchService


FIXTURE_DIR = Path(__file__).parent / "fixtures"



def test_three_way_match_returns_expected_statuses() -> None:
    sample_payloads = json.loads((FIXTURE_DIR / "sample_documents.json").read_text(encoding="utf-8"))
    expected = json.loads((FIXTURE_DIR / "expected_match_results.json").read_text(encoding="utf-8"))

    results = ThreeWayMatchService().run(parse_documents(sample_payloads))
    compact = [{"bundle_key": item.bundle_key, "status": item.status} for item in results]

    assert compact == expected



def test_first_bundle_matches_on_purchase_request_number() -> None:
    sample_payloads = json.loads((FIXTURE_DIR / "sample_documents.json").read_text(encoding="utf-8"))
    results = ThreeWayMatchService().run(parse_documents(sample_payloads))
    first = results[0]

    assert "purchase_request_no" in first.matched_by
    assert first.status == "matched"
