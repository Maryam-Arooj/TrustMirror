"""Content Agent: reads the page for contact, payment, price, policy, reviews, social (stub until P04)."""
from backend.scoring.rules import UNKNOWN


def check_content(html: str | None, url: str = "") -> dict:
    """Return content signals with evidence. Stub: everything unknown."""
    print(f"[Content] {url or 'page'} -> stub (no page reading in December)")
    names = ["brand", "contact", "payment", "price", "return_policy", "reviews", "social"]
    return {
        "is_shop": None,            # None = not decided yet; False -> not_a_shop
        "claimed_brand": None,      # brand name the page claims, if any
        "signals": {n: UNKNOWN for n in names},
        "evidence": {n: "not checked yet" for n in names},
    }
