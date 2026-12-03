"""Scoring v1.1: turns the 9 check signals into a 0-100 risk score (MASTER_ROADMAP section 3).

Signals are 0, 0.5, 1, UNKNOWN (could not be measured) or NA (does not apply).
UNKNOWN and NA are left out of the weight sum and never count as risky.
Pure Python, no network: this is the score users see (D-27).
"""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from backend import config

UNKNOWN = "unknown"
NA = "na"
CHECKS = list(config.WEIGHTS.keys())


# ---------- helpers that turn raw findings into signals ----------

def _add_months(d: date, months: int) -> date:
    """Return the same day `months` later (clamped to month end)."""
    month_index = d.month - 1 + months
    year, month = d.year + month_index // 12, month_index % 12 + 1
    days_in_month = [31, 29 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 28,
                     31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    return date(year, month, min(d.day, days_in_month))


def domain_age_signal(registered, checked):
    """< 6 months = 1, 6-12 months = 0.5 (exactly 6 counts as 0.5), > 12 months = 0."""
    if registered is None or checked is None:
        return UNKNOWN
    if checked < _add_months(registered, 6):
        return 1
    if checked <= _add_months(registered, 12):
        return 0.5
    return 0


def owner_signal(hidden):
    """Owner hidden on WHOIS = 1, visible = 0."""
    if hidden is None:
        return UNKNOWN
    return 1 if hidden else 0


def brand_signal(claims_brand, is_official_domain):
    """Claims a brand / 'official' on a non-official domain = 1; no brand claim = N/A (D-21)."""
    if claims_brand is None:
        return UNKNOWN
    if not claims_brand:
        return NA
    return 0 if is_official_domain else 1


def contact_signal(has_phone, has_address, has_free_email_or_whatsapp):
    """Only free email/WhatsApp, no phone and no address = 1; partial = 0.5; full = 0."""
    if has_phone is None or has_address is None:
        return UNKNOWN
    if has_phone and has_address:
        return 0
    if not has_phone and not has_address:
        return 1 if has_free_email_or_whatsapp else UNKNOWN
    return 0.5


def payment_signal(advance_only):
    """Advance payment only, no COD = 1."""
    if advance_only is None:
        return UNKNOWN
    return 1 if advance_only else 0


def price_signal(max_discount_pct, is_brand_copy=False, median_price=None, reference_price=None):
    """Max discount >= 50% = 1 for every shop; reference-price rule only for brand copies (D-21)."""
    if max_discount_pct is None and (median_price is None or reference_price is None):
        return UNKNOWN
    if max_discount_pct is not None and max_discount_pct >= config.DISCOUNT_RISK_PCT:
        return 1
    if (is_brand_copy and median_price is not None and reference_price
            and median_price <= config.REFERENCE_PRICE_RATIO * reference_price):
        return 1
    return 0


def presence_signal(present):
    """Return policy / proper social links: missing = 1, present = 0."""
    if present is None:
        return UNKNOWN
    return 0 if present else 1


def reviews_signal(suspicious):
    """Identical, same-date or generic reviews = 1."""
    if suspicious is None:
        return UNKNOWN
    return 1 if suspicious else 0


# ---------- the formula ----------

def is_known(signal):
    """True when the signal is a number (not UNKNOWN or NA)."""
    return signal not in (UNKNOWN, NA, None)


def risk_level(score):
    """Low 0-29, Medium 30-59, High 60-100."""
    if score <= config.LOW_MAX:
        return "Low"
    if score <= config.MEDIUM_MAX:
        return "Medium"
    return "High"


def _round_half_up(value):
    """Round to a whole number the way people do by hand (59.5 -> 60)."""
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def score(signals, evidence=None):
    """Compute Risk = 100 x sum(w*s) / sum(w) over known checks, with a breakdown table.

    signals: dict check -> 0 / 0.5 / 1 / UNKNOWN / NA. Missing checks count as UNKNOWN.
    evidence: optional dict check -> short text shown in the breakdown.
    """
    evidence = evidence or {}
    unknown_names = set(signals) - set(CHECKS)
    if unknown_names:
        raise ValueError(f"Unknown check names: {sorted(unknown_names)}")

    breakdown, sum_w, sum_ws, known = [], 0, 0.0, 0
    for check in CHECKS:
        s = signals.get(check, UNKNOWN)
        if is_known(s) and s not in (0, 0.5, 1):
            raise ValueError(f"Bad signal for {check}: {s!r}")
        w = config.WEIGHTS[check]
        row = {"check": check, "value_found": evidence.get(check, ""), "signal": s,
               "weight": w, "points": None}
        if is_known(s):
            known += 1
            sum_w += w
            sum_ws += w * s
            row["points"] = w * s
        breakdown.append(row)

    if known < config.MIN_KNOWN_CHECKS:
        return {"state": "not_enough_data", "score": None, "level": None,
                "known_checks": known, "sum_w": sum_w, "sum_ws": sum_ws, "breakdown": breakdown}

    value = _round_half_up(100 * sum_ws / sum_w)
    return {"state": "scored", "score": value, "level": risk_level(value),
            "known_checks": known, "sum_w": sum_w, "sum_ws": sum_ws, "breakdown": breakdown}
