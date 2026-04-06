from decimal import Decimal

from three_way_match_agent.normalizers import normalize_reference, normalize_vendor_name, parse_amount



def test_normalize_vendor_name_removes_legal_suffixes() -> None:
    assert normalize_vendor_name("Example Components Co., Ltd.") == "example components"
    assert normalize_vendor_name("Example Components Inc.") == "example components"



def test_normalize_reference_compacts_symbols() -> None:
    assert normalize_reference("PR-0001") == "pr0001"



def test_parse_amount_accepts_currency_strings() -> None:
    assert parse_amount("¥120,000") == Decimal("120000")
