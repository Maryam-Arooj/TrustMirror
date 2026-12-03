"""Orchestrator: runs the agents in order and always returns one of the 6 result states.

Order (RESULT_RULES section 5): cheap checks first, LLM last.
URL check -> official list -> Domain Agent -> fetch -> Content Agent -> Risk Judge -> Explainer.
"""
from datetime import datetime, timezone, timedelta

from backend import config
from backend.agents.content import check_content
from backend.agents.domain import check_domain
from backend.agents.explainer import explain
from backend.brands import find_brand_by_name, find_official
from backend.fetch.safe_fetch import fetch
from backend.scoring import rules
from backend.url_utils import normalise

PKT = timezone(timedelta(hours=5))


def _base(url, host, state):
    """Empty result in the final JSON shape."""
    return {
        "input_url": url, "domain": host, "state": state,
        "score": None, "level": None, "breakdown": [],
        "reasons_en": [], "reasons_ur": [],
        "brand": None, "official_link": None,
        "disclaimer_en": config.DISCLAIMER_EN, "disclaimer_ur": config.DISCLAIMER_UR,
        "checked_at": datetime.now(PKT).isoformat(timespec="seconds"),
    }


def check_url(url: str) -> dict:
    """Check one link and return a result dict. Never raises."""
    try:
        return _check(url)
    except Exception as exc:  # last safety net: never crash (D-19)
        print(f"[Orchestrator] unexpected error for {url!r}: {exc!r}")
        result = _base(url, None, "unreachable")
        result["reasons_en"] = ["Something went wrong while checking. Please try again."]
        result["reasons_ur"] = ["Check karte waqt masla hua. Dobara koshish karein."]
        return result


def _check(url):
    """Main pipeline (agents are stubs in December)."""
    host, clean = normalise(url)
    if not host:
        r = _base(url, None, "invalid_url")
        r["reasons_en"], r["reasons_ur"] = ["This link is not valid."], ["Link sahi nahi hai."]
        return r
    print(f"[Orchestrator] {clean}")

    official = find_official(host)
    if official:
        r = _base(url, host, "official")
        r["level"] = "Low"
        r["brand"] = official["brand"]
        r["official_link"] = "https://" + official["official_domains"][0]
        r["reasons_en"] = [f"Verified official site of {official['brand']}."]
        r["reasons_ur"] = [f"Yeh {official['brand']} ki tasdeeq shuda official site hai."]
        return r

    dom = check_domain(clean)
    page = fetch(clean)
    if page.get("ok") is False and dom.get("reachable") is False:
        r = _base(url, host, "unreachable")
        r["reasons_en"], r["reasons_ur"] = ["The site did not open."], ["Site nahi khuli."]
        return r

    content = check_content(page.get("html"), clean)
    if content.get("is_shop") is False:
        r = _base(url, host, "not_a_shop")
        r["reasons_en"], r["reasons_ur"] = ["This does not look like an online shop."], ["Yeh online shop nahi lagti."]
        return r

    signals = {**dom["signals"], **content["signals"]}
    evidence = {**dom["evidence"], **content["evidence"]}
    judged = rules.score(signals, evidence)

    r = _base(url, host, judged["state"])
    r["score"], r["level"], r["breakdown"] = judged["score"], judged["level"], judged["breakdown"]
    brand = find_brand_by_name(content.get("claimed_brand"))
    if brand:
        r["brand"] = brand["brand"]
        r["official_link"] = "https://" + brand["official_domains"][0]
    if judged["state"] == "scored":
        r.update(explain(judged, r["brand"]))
    else:
        r["reasons_en"] = ["Not enough data to judge this site yet."]
        r["reasons_ur"] = ["Is site ko parakhne ke liye maloomat kafi nahi."]
    return r
