"""Lexical domain analysis (real, no network): brand similarity, keyword patterns, cheap TLDs.

Used by the Security Report ("Domain analysis" tab) and the impersonating-domains panel.
These are discovery hints for the analyst; they do not change the risk score (RESULT_RULES 3).
"""
from difflib import SequenceMatcher

from backend.brands import load_brands
from backend.url_utils import registered_domain

CHEAP_TLDS = {"shop", "store", "online", "site", "xyz", "top", "buzz", "click", "live"}
SHOP_WORDS = ["official", "online", "store", "shop", "sale", "outlet", "pk", "pakistan", "hq", "direct",
              "clothing", "apparel", "lawn", "collection", "factory", "estore", "usa"]
HOSTING_PLATFORMS = {"myshopify.com": "Shopify", "wixsite.com": "Wix", "webflow.io": "Webflow",
                     "blogspot.com": "Blogger", "netlify.app": "Netlify", "vercel.app": "Vercel"}


def _label(host: str) -> str:
    """Main name of a domain without TLD and hyphens: 'pk-sapphire.online' -> 'pksapphire'."""
    reg = registered_domain(host)
    name = reg.split(".")[0]
    return name.replace("-", "")


def _ratio(a: str, b: str) -> float:
    """Similarity between two strings, 0..1."""
    return SequenceMatcher(None, a, b).ratio() if a and b else 0.0


def analyze(host: str, brands=None) -> dict:
    """Return lexical facts about a host. Never raises."""
    try:
        return _analyze(host, brands)
    except Exception:  # analysis is a hint only; never crash a report
        return {"host": host, "factors": [], "similarity": 0, "closest_brand": None}


def _analyze(host, brands):
    """Work out platform, TLD, closest brand, similarity and pattern factors."""
    brands = brands if brands is not None else load_brands()
    host = (host or "").lower()
    platform = next((name for suffix, name in HOSTING_PLATFORMS.items() if host.endswith("." + suffix)), None)
    if platform:
        sub = host.split(".")[0]
        label, tld = sub.replace("-", ""), host.split(".", 1)[1]
    else:
        reg = registered_domain(host)
        label, tld = _label(host), reg.split(".", 1)[1] if "." in reg else ""

    best = (0.0, None, None)
    for b in brands:
        targets = [d.split(".")[0].replace("-", "") for d in b["official_domains"]]
        targets += [k.replace(" ", "").replace(".", "") for k in b["keywords"] if len(k.replace(" ", "")) >= 4]
        for tgt in targets:
            score = _ratio(label, tgt)
            if tgt in label:
                score = max(score, 0.75 + 0.25 * len(tgt) / max(len(label), 1))
            if score > best[0]:
                best = (score, b, tgt)

    sim, brand, target = best
    factors = []
    keyword_hit = bool(brand and target and target in label)
    if keyword_hit:
        factors.append({"key": "brand_keyword", "text": f"Contains the brand name '{target}'", "severity": "high"})
    elif brand and sim >= 0.8:
        factors.append({"key": "typo", "text": f"Looks like a misspelling of '{target}'", "severity": "high"})
    extra = [w for w in SHOP_WORDS if w in label and not (target and w in target)]
    if extra and (keyword_hit or sim >= 0.8):
        factors.append({"key": "extra_words", "text": "Brand name plus extra words: " + ", ".join(extra), "severity": "medium"})
    if tld.split(".")[-1] in CHEAP_TLDS:
        factors.append({"key": "cheap_tld", "text": f"Uses a low-cost domain ending (.{tld})", "severity": "medium"})
    if platform:
        factors.append({"key": "platform", "text": f"Hosted as a {platform} sub-site, not its own domain", "severity": "medium"})
    if "-" in host.split(".")[0]:
        factors.append({"key": "hyphen", "text": "Hyphen in the name", "severity": "low"})

    official = brand["official_domains"][0] if brand and sim >= 0.6 else None
    return {
        "host": host, "label": label, "tld": tld, "platform": platform,
        "closest_brand": brand["brand"] if brand and sim >= 0.6 else None,
        "closest_official": official,
        "similarity": round(sim * 100) if sim >= 0.6 else round(sim * 100),
        "factors": factors,
    }
