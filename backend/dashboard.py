"""Brand dashboard data: the 10 brands and the suspicious links collected in data/seed_links.csv."""
import csv
import re

from backend import config
from backend.brands import load_brands
from backend.lexical import analyze

BANNED = re.compile(r"\b(scam|fake|fraud)(s|ulent|ster|sters)?\b", re.I)


def _clean(text: str) -> str:
    """Apply the wording rule (RESULT_RULES 4) to collected notes."""
    return BANNED.sub("risk", text or "")

STATUS = {
    "high-risk": ("reported", "Reported high risk", "High risk report mila"),
    "needs-check": ("pending", "Waiting for automatic check", "Automatic check ka intezar"),
}
DEFAULT_STATUS = ("manual", "Needs manual check", "Haath se check karna hai")


def slug(name: str) -> str:
    """URL-safe brand id, e.g. 'J. Junaid Jamshed' -> 'j-junaid-jamshed'."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _source_label(text: str) -> str:
    """Short, neutral name of where a link was reported."""
    t = (text or "").lower()
    for key, label in (("jacana", "Jacana"), ("phishdestroy", "PhishDestroy"), ("malwaretips", "MalwareTips"),
                       ("scamadviser", "ScamAdviser"), ("trustpilot", "Trustpilot"), ("reddit", "Reddit"),
                       ("facebook", "Facebook group"), ("generator", "Keyword generator")):
        if key in t:
            return label
    return "Manual research"


def _load_links():
    """Rows of seed_links.csv as dicts (empty list if missing)."""
    try:
        with open(config.SEED_LINKS_CSV, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def _site(row):
    """One table row for the dashboard, with real lexical analysis for the detail panel."""
    code, en, ur = STATUS.get(row.get("candidate_label", ""), DEFAULT_STATUS)
    lex = analyze(row["url"])
    target = row.get("brand_targeted", "").split(" (")[0]
    return {"domain": row["url"], "source": _source_label(row.get("source", "")),
            "first_seen": row.get("found_on", ""), "status": code, "status_en": en, "status_ur": ur,
            "target": "No brand" if target.lower().startswith("none") else target,
            "note": _clean(row.get("why_suspicious", "")),
            "similarity": lex.get("similarity", 0), "closest_official": lex.get("closest_official"),
            "factors": lex.get("factors", []), "platform": lex.get("platform"), "tld": lex.get("tld"),
            "evidence_url": row.get("evidence_url", "") if row.get("evidence_url", "").startswith("http") else ""}


def overview():
    """Totals plus one card per brand, plus 'other' groups for brands outside the list."""
    brands = load_brands()
    links = _load_links()
    cards, used = [], set()
    for b in brands:
        mine = [r for r in links if r.get("brand_targeted", "").lower().startswith(b["brand"].lower())]
        used.update(id(r) for r in mine)
        sites = [_site(r) for r in mine]
        cards.append({"brand": b["brand"], "slug": slug(b["brand"]), "official": b["official_domains"][0],
                      "official_all": b["official_domains"], "sites": sites,
                      "reported": sum(s["status"] == "reported" for s in sites),
                      "pending": sum(s["status"] != "reported" for s in sites)})
    rest = [r for r in links if id(r) not in used]
    other_brand = [_site(r) for r in rest if not r.get("brand_targeted", "").lower().startswith("none")]
    no_brand = [_site(r) for r in rest if r.get("brand_targeted", "").lower().startswith("none")]
    all_sites = [s for c in cards for s in c["sites"]] + other_brand + no_brand
    totals = {"tracked": len(all_sites), "reported": sum(s["status"] == "reported" for s in all_sites),
              "pending": sum(s["status"] != "reported" for s in all_sites), "brands": len(brands)}
    by_source = {}
    for x in all_sites:
        by_source[x["source"]] = by_source.get(x["source"], 0) + 1
    by_tld = {}
    for x in all_sites:
        key = "." + (x["tld"] or "?").split(".")[-1] if not x["platform"] else x["platform"]
        by_tld[key] = by_tld.get(key, 0) + 1
    charts = {
        "status": [("reported", totals["reported"]), ("pending", sum(s["status"] == "pending" for s in all_sites)),
                   ("manual", sum(s["status"] == "manual" for s in all_sites))],
        "by_brand": sorted([(c["brand"], len(c["sites"])) for c in cards] + [("Other brands", len(other_brand)), ("No brand", len(no_brand))],
                           key=lambda kv: -kv[1]),
        "by_source": sorted(by_source.items(), key=lambda kv: -kv[1]),
        "by_tld": sorted(by_tld.items(), key=lambda kv: -kv[1])[:6],
    }
    return {"totals": totals, "cards": cards, "other_brand": other_brand, "no_brand": no_brand,
            "all_sites": all_sites, "charts": charts}


def brand_detail(brand_slug: str):
    """One brand card with its sites, or None."""
    for c in overview()["cards"]:
        if c["slug"] == brand_slug:
            return c
    return None
