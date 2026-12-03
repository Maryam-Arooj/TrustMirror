"""Scoring v1.1 tests: worked examples from MASTER_ROADMAP / RESULT_RULES."""
from datetime import date

import pytest

from backend.scoring import rules
from backend.scoring.rules import NA, UNKNOWN


def test_non_brand_scam_shop_is_100_high():
    """New non-brand shop, advance only, Gmail, 70% off: brand N/A, everything else risky."""
    signals = {
        "domain_age": rules.domain_age_signal(date(2026, 10, 1), date(2026, 12, 3)),
        "owner": rules.owner_signal(True),
        "brand": rules.brand_signal(claims_brand=False, is_official_domain=False),
        "contact": rules.contact_signal(False, False, True),
        "payment": rules.payment_signal(True),
        "price": rules.price_signal(70),
        "return_policy": rules.presence_signal(False),
        "reviews": rules.reviews_signal(True),
        "social": rules.presence_signal(False),
    }
    assert signals["brand"] == NA
    r = rules.score(signals)
    assert r["state"] == "scored"
    assert r["score"] == 100
    assert r["level"] == "High"
    assert r["sum_w"] == 80          # brand weight 20 left out


def test_all_unknown_is_not_enough_data():
    r = rules.score({})
    assert r["state"] == "not_enough_data"
    assert r["score"] is None
    assert r["known_checks"] == 0


def test_three_known_checks_is_not_enough_data():
    r = rules.score({"owner": 1, "payment": 1, "price": 1})
    assert r["state"] == "not_enough_data"


def test_brand_na_excluded_from_sum_w():
    with_na = rules.score({"domain_age": 0, "owner": 0, "contact": 0, "payment": 1, "brand": NA})
    assert with_na["sum_w"] == 20 + 10 + 10 + 15
    assert with_na["score"] == round(100 * 15 / 55)


def test_unknown_is_never_risky():
    """Unknown checks must not raise the score."""
    base = {"domain_age": 0, "owner": 0, "contact": 0, "payment": 0}
    assert rules.score(base)["score"] == 0
    assert rules.score({**base, "reviews": UNKNOWN, "social": UNKNOWN})["score"] == 0


@pytest.mark.parametrize("registered, checked, expected", [
    (date(2026, 6, 3), date(2026, 12, 3), 0.5),    # exactly 6 months -> 0.5
    (date(2026, 6, 4), date(2026, 12, 3), 1),      # one day short of 6 months
    (date(2025, 12, 3), date(2026, 12, 3), 0.5),   # exactly 12 months -> 0.5
    (date(2025, 12, 2), date(2026, 12, 3), 0),     # more than 12 months
    (date(2026, 8, 31), date(2027, 2, 28), 0.5),   # month-end clamping
    (None, date(2026, 12, 3), UNKNOWN),
])
def test_domain_age_boundaries(registered, checked, expected):
    assert rules.domain_age_signal(registered, checked) == expected


def test_pksapphire_like_example_is_high():
    """Brand copy, ~7-month domain, hidden owner, Gmail only, 50% off, empty social; rest unknown."""
    signals = {
        "domain_age": rules.domain_age_signal(date(2026, 4, 30), date(2026, 11, 24)),
        "owner": 1,
        "brand": rules.brand_signal(True, is_official_domain=False),
        "contact": rules.contact_signal(False, False, True),
        "price": rules.price_signal(50, is_brand_copy=True),
        "social": rules.presence_signal(False),
    }
    r = rules.score(signals)
    # sum_w = 20+10+20+10+10+5 = 75 ; sum_ws = 10+10+20+10+10+5 = 65 ; 86.67 -> 87
    assert (r["sum_w"], r["sum_ws"], r["score"], r["level"]) == (75, 65, 87, "High")


def test_official_genuine_style_is_low():
    signals = {"domain_age": 0, "owner": 0, "brand": 0, "contact": 0, "payment": 0,
               "price": 0, "return_policy": 0, "reviews": 0, "social": 0}
    r = rules.score(signals)
    assert (r["score"], r["level"]) == (0, "Low")


@pytest.mark.parametrize("score, level", [(0, "Low"), (29, "Low"), (30, "Medium"),
                                          (59, "Medium"), (60, "High"), (100, "High")])
def test_level_boundaries(score, level):
    assert rules.risk_level(score) == level


def test_rounding_half_up():
    assert rules._round_half_up(59.5) == 60
    assert rules._round_half_up(29.5) == 30


def test_price_reference_rule_only_for_brand_copies():
    assert rules.price_signal(20, is_brand_copy=True, median_price=2000, reference_price=5000) == 1
    assert rules.price_signal(20, is_brand_copy=False, median_price=2000, reference_price=5000) == 0
    assert rules.price_signal(None) == UNKNOWN


def test_contact_partial_and_unknown():
    assert rules.contact_signal(True, False, True) == 0.5
    assert rules.contact_signal(True, True, False) == 0
    assert rules.contact_signal(None, False, True) == UNKNOWN


def test_breakdown_can_be_recomputed_by_hand():
    r = rules.score({"domain_age": 1, "owner": 0, "contact": 0.5, "payment": 1})
    rows = [b for b in r["breakdown"] if b["points"] is not None]
    assert sum(b["points"] for b in rows) == r["sum_ws"]
    assert len(r["breakdown"]) == 9


def test_bad_inputs_are_rejected():
    with pytest.raises(ValueError):
        rules.score({"followers": 1})
    with pytest.raises(ValueError):
        rules.score({"owner": 2})
