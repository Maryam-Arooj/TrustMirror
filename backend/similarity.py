"""Similarity Agent (D-39): how closely an unknown website copies a brand's official website.

Our own algorithm. Four analyzers give a similarity in 0..1:
  URL        name similarity of the two domains (real now, backend/lexical.py + SequenceMatcher)
  Visual     perceptual hash (pHash) of screenshots and logo, 1 - hamming/64   (demo now, real in P02/P04)
  Structure  Jaccard similarity of HTML tag-path shingles                      (demo now, real in P04)
  Content    TF-IDF cosine similarity of visible text                          (demo now, real in P04)
Impersonation score = 100 x weighted mean (weights below), later compared with an ML model (P06).
The impersonation score is shown next to the risk score; it does not change the 9-check formula.
"""
import hashlib
import json
from difflib import SequenceMatcher

from backend import config
from backend.url_utils import registered_domain

WEIGHTS = {"url": 0.20, "visual": 0.35, "structure": 0.20, "content": 0.25}
THRESHOLDS = (40, 70)   # < 40 different site, 40-69 partly similar, >= 70 likely impersonation
_FILE = config.DATA_DIR / "demo" / "similarity.json"
_SHOTS = config.DATA_DIR / "demo" / "shots.json"


def _shots():
    """Demo screenshots and the pHash results computed from them (scripts/make_demo_shots.py)."""
    try:
        return json.loads(_SHOTS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"shots": {}, "pairs": {}}


def screenshot(domain: str):
    """Demo screenshot of a website with boxes around risk evidence, or None."""
    return _shots().get("shots", {}).get(domain)


def _name(domain: str) -> str:
    """Main name of a domain or Shopify sub-site, without hyphens."""
    d = domain.lower()
    if d.endswith(".myshopify.com"):
        return d.split(".")[0].replace("-", "")
    return registered_domain(d).split(".")[0].replace("-", "")


def url_similarity(candidate: str, official: str) -> float:
    """Real: SequenceMatcher ratio of the two names, boosted when one contains the other."""
    a, b = _name(candidate), _name(official)
    r = SequenceMatcher(None, a, b).ratio()
    core = b.replace("online", "").replace("shop", "")
    if len(core) >= 4 and core in a:
        r = max(r, 0.75 + 0.25 * len(core) / max(len(a), 1))
    return round(r, 2)


def name_diff(candidate: str, official: str):
    """Character-level diff of the two names (real): lists of (text, same/changed) for each side."""
    a, b = _name(candidate), _name(official)
    sm = SequenceMatcher(None, a, b)
    left, right = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            left.append((a[i1:i2], "same")); right.append((b[j1:j2], "same"))
        else:
            if i2 > i1:
                left.append((a[i1:i2], "changed"))
            if j2 > j1:
                right.append((b[j1:j2], "changed"))
    return left, right


def combine(scores: dict) -> int:
    """Our impersonation score: weighted mean of the four similarities, 0..100."""
    total = sum(WEIGHTS[k] * scores[k] for k in WEIGHTS)
    return round(100 * total / sum(WEIGHTS.values()))


def verdict(score: int) -> str:
    """Band name for an impersonation score."""
    return "high" if score >= THRESHOLDS[1] else "medium" if score >= THRESHOLDS[0] else "low"


def phash_bits(seed: str, flip: int) -> tuple:
    """Two 64-bit demo hashes that differ in exactly `flip` bits (shows how pHash comparison works)."""
    h = hashlib.sha256(seed.encode()).digest()
    a = [(h[i // 8] >> (i % 8)) & 1 for i in range(64)]
    order = sorted(range(64), key=lambda i: hashlib.md5(f"{seed}{i}".encode()).hexdigest())
    b = a[:]
    for i in order[:flip]:
        b[i] = 1 - b[i]
    return a, b


def _pairs():
    """Demo pairs from data/demo/similarity.json."""
    try:
        return json.loads(_FILE.read_text(encoding="utf-8")).get("pairs", [])
    except (OSError, ValueError):
        return []


def pair_list():
    """(candidate, official) options for the compare page."""
    return [(p["candidate"], p["official"]) for p in _pairs()]


def compare(candidate: str):
    """Full comparison for one demo candidate, or None."""
    p = next((x for x in _pairs() if x["candidate"] == candidate), None)
    if p is None:
        return None
    data = _shots()
    img = data.get("pairs", {}).get(p["candidate"])
    if img:   # pHash really computed from the two (demo) screenshots
        visual, a, b, flip = img["visual"], img["hash_a"], img["hash_b"], img["hamming"]
    else:
        visual = p["visual"]
        flip = round((1 - visual) * 64)
        a, b = phash_bits(p["candidate"], flip)
    scores = {"url": url_similarity(p["candidate"], p["official"]), "visual": visual,
              "structure": p["structure"], "content": p["content"]}
    total = combine(scores)
    diff_c, diff_o = name_diff(p["candidate"], p["official"])
    return {**p, "scores": scores, "score": total, "verdict": verdict(total), "weights": WEIGHTS,
            "diff_c": diff_c, "diff_o": diff_o,
            "hash_a": a, "hash_b": b, "hamming": flip, "img": img,
            "shot_c": data.get("shots", {}).get(p["candidate"]), "shot_o": data.get("shots", {}).get(p["official"]),
            "jaccard": round(p["html"]["shared"] / p["html"]["total"], 2)}


def for_report(domain: str):
    """Compact similarity block for a security report (demo pairs only for now)."""
    return compare(domain)
