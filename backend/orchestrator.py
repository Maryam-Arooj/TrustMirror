"""Orchestrator: runs the agents in order and always returns one of the 6 result states.

Order (RESULT_RULES section 5): cheap checks first, LLM last.
URL check -> official list -> Domain Agent -> fetch -> Content Agent -> Risk Judge -> Explainer.
Until P02-P04, agent outputs for a few example sites come from data/demo (D-35); scoring is always real.
"""
from datetime import datetime, timezone, timedelta

from backend import config
from backend.agents.content import check_content
from backend.agents.domain import check_domain
from backend.agents.explainer import explain
from backend.brands import find_brand_by_name, find_official
from backend.demo import get_demo
from backend.fetch.safe_fetch import fetch
from backend.lexical import analyze
from backend.scoring import rules
from backend.url_utils import normalise

PKT = timezone(timedelta(hours=5))


def _base(url, host, state):
    """Empty result in the final JSON shape."""
    return {
        "input_url": url, "domain": host, "state": state,
        "score": None, "level": None, "breakdown": [], "sum_w": None, "sum_ws": None,
        "reasons": [], "reasons_en": [], "reasons_ur": [],
        "brand": None, "official_link": None,
        "disclaimer_en": config.DISCLAIMER_EN, "disclaimer_ur": config.DISCLAIMER_UR,
        "checked_at": datetime.now(PKT).strftime("%d %b %Y, %I:%M %p PKT"),
        "demo": config.DEMO_MODE,
        "intel": {}, "lexical": {}, "passed": [], "confidence": None, "known_checks": 0,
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


def _agents(host, clean):
    """Domain + fetch + content. Demo data for example sites, stubs otherwise."""
    demo = get_demo(host)
    if demo is not None:
        print(f"[Orchestrator] {host} -> demo agent data")
        dom = {"signals": {k: v for k, v in demo["signals"].items() if k in ("domain_age", "owner")},
               "evidence": {k: v for k, v in demo["evidence"].items() if k in ("domain_age", "owner")},
               "reachable": demo.get("reachable")}
        content = {"is_shop": demo.get("is_shop"), "claimed_brand": demo.get("claimed_brand"),
                   "signals": {k: v for k, v in demo["signals"].items() if k not in ("domain_age", "owner")},
                   "evidence": {k: v for k, v in demo["evidence"].items() if k not in ("domain_age", "owner")}}
        content["intel"] = demo.get("intel", {})
        return dom, {"ok": demo.get("reachable")}, content
    dom = check_domain(clean)
    page = fetch(clean)
    content = check_content(page.get("html"), clean)
    return dom, page, content


def _check(url):
    """Main pipeline."""
    host, clean = normalise(url)
    if not host:
        r = _base(url, None, "invalid_url")
        r["reasons_en"], r["reasons_ur"] = ["This link is not valid."], ["Link sahi nahi hai."]
        return r
    print(f"[Orchestrator] {clean}")

    official = find_official(host)
    if official:
        r = _base(url, host, "official")
        r["lexical"] = analyze(host)
        r["level"] = "Low"
        r["brand"] = official["brand"]
        r["official_link"] = "https://" + official["official_domains"][0]
        r["reasons_en"] = [f"Verified official site of {official['brand']}."]
        r["reasons_ur"] = [f"Yeh {official['brand']} ki tasdeeq shuda official site hai."]
        return r

    dom, page, content = _agents(host, clean)
    intel, lexical = content.get("intel", {}), analyze(host)

    if page.get("ok") is False or dom.get("reachable") is False:
        r = _base(url, host, "unreachable")
        dom_only = rules.score(dom["signals"], dom["evidence"])
        r["breakdown"] = [b for b in dom_only["breakdown"] if b["points"] is not None]
        r["intel"], r["lexical"] = intel, lexical
        r["reasons_en"], r["reasons_ur"] = ["The site did not open."], ["Site nahi khuli."]
        return r

    if content.get("is_shop") is False:
        r = _base(url, host, "not_a_shop")
        r["intel"], r["lexical"] = intel, lexical
        r["reasons_en"], r["reasons_ur"] = ["This does not look like an online shop."], ["Yeh online shop nahi lagti."]
        return r

    signals = {**dom["signals"], **content["signals"]}
    evidence = {**dom["evidence"], **content["evidence"]}
    judged = rules.score(signals, evidence)

    r = _base(url, host, judged["state"])
    r.update({k: judged[k] for k in ("score", "level", "breakdown", "sum_w", "sum_ws")})
    r["known_checks"] = judged["known_checks"]
    r["intel"], r["lexical"] = intel, lexical
    applicable = sum(1 for b in judged["breakdown"] if b["signal"] != rules.NA)
    r["confidence"] = round(100 * judged["known_checks"] / applicable) if applicable else 0
    r["passed"] = [b for b in judged["breakdown"] if b["points"] == 0]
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
