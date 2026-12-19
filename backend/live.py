"""Live monitor feed (D-38). DEMO: a simulated stream until the nightly jobs and database exist (P02-P08).

Rules for the simulation, so it never invents facts about real websites:
- Risk scores only come from the real formula on the demo example sites (data/demo).
- Collected domains (seed_links.csv) only appear as "added to watch list" with their real source.
- Real scans made in this session (history) are shown as real events.
"""
import random
import time
from collections import deque
from datetime import datetime

from backend.dashboard import overview
from backend.demo import demo_examples
from backend.geo import CITIES, demo_host, place, xy
from backend.similarity import compare as compare_sim
from backend.history import all_scans
from backend.orchestrator import PKT, check_url

BUYER_CITIES = {"Lahore": (31.55, 74.34), "Karachi": (24.86, 67.01), "Faisalabad": (31.42, 73.08),
                "Samundri": (31.06, 72.95), "Islamabad": (33.68, 73.05), "Multan": (30.20, 71.47),
                "Peshawar": (34.01, 71.58), "Quetta": (30.18, 66.98)}
EVERY_S = 2.4
_EVENTS: deque = deque(maxlen=300)
_STATE = {"next_id": 1, "last": None, "seen_scans": set(), "checks": 0, "high": 0, "found": 0, "started": None}
_RNG = random.Random(42)


def _now():
    """Current time in Pakistan."""
    return datetime.now(PKT)


def _push(kind, agent, text, level="info", domain=None, point=None, real=False):
    """Add one event."""
    ev = {"id": _STATE["next_id"], "time": _now().strftime("%H:%M:%S"), "ts": time.time(), "kind": kind,
          "agent": agent, "text": text, "level": level, "domain": domain, "point": point, "real": real}
    _STATE["next_id"] += 1
    _EVENTS.append(ev)
    return ev


def _demo_pipeline(rng):
    """Domain -> Content -> Risk Judge events for one demo example (score from the real formula)."""
    host = rng.choice([h for h in demo_examples() if h not in ("wikipedia.org",)])
    r = check_url(host)
    city = rng.choice(list(BUYER_CITIES))
    lat, lon = BUYER_CITIES[city]
    x, y = xy(lat, lon)
    _push("buyer", "Orchestrator", f"Buyer check started from {city}", "info", host, {"x": x, "y": y, "type": "buyer"})
    ev = {b["check"]: b for b in r.get("breakdown", [])}
    age = ev.get("domain_age", {}).get("value_found")
    if age:
        _push("agent", "Domain Agent", f"{age} · owner {((ev.get('owner') or {}).get('value_found') or 'unknown').lower()}", "info", host)
    server = (r.get("intel") or {}).get("server") or {}
    if server.get("country"):
        p = place(server["country"])
        if p:
            _push("agent", "Domain Agent", f"Server located in {server['country']} ({server.get('isp', '')})", "info", host,
                  {"x": p["x"], "y": p["y"], "type": "server"})
    pay = ev.get("payment", {}).get("value_found")
    if pay and pay != "Could not read":
        _push("agent", "Content Agent", f"Payment: {pay}", "info", host)
    sim = compare_sim(host)
    if sim:
        _push("agent", "Similarity Agent", f"Looks like {sim['official']} · impersonation {sim['score']}/100", sim["verdict"], host)
    if r["state"] == "scored":
        lvl = r["level"].lower()
        _STATE["checks"] += 1
        _STATE["high"] += lvl == "high"
        _push("verdict", "Risk Judge", f"Score {r['score']}/100 · {r['level']} risk", lvl, host)
    elif r["state"] == "official":
        _STATE["checks"] += 1
        _push("verdict", "Risk Judge", f"Verified official site of {r['brand']}", "official", host)
    else:
        _STATE["checks"] += 1
        _push("verdict", "Risk Judge", r["state"].replace("_", " ").capitalize(), "neutral", host)


def _discovery(rng, sites):
    """A collected domain joins the watch list (real domain, real source; demo hosting point)."""
    s = rng.choice(sites)
    isp, country = demo_host(s["domain"], s.get("platform"), s.get("source"))
    p = place(country)
    lvl = "high" if s["status"] == "reported" else "medium"
    target = s["target"] if s["target"] != "No brand" else "no brand"
    _push("discovery", "Discovery Agent", f"Watch-list re-check: copies {target} · reported by {s['source']}", lvl, s["domain"],
          {"x": p["x"], "y": p["y"], "type": "threat"})
    if s.get("similarity"):
        _push("agent", "Similarity Agent", f"Name similarity {s['similarity']}% to {s.get('closest_official') or target}", lvl, s["domain"])


def _real_scans():
    """Scans made by people in this session appear as real events."""
    for r in reversed(all_scans()):
        sid = r.get("scan_id")
        if sid in _STATE["seen_scans"]:
            continue
        _STATE["seen_scans"].add(sid)
        if _STATE["started"] is None:
            continue
        lvl = r["level"].lower() if r["state"] == "scored" else ("official" if r["state"] == "official" else "neutral")
        label = f"{r['score']}/100 · {r['level']} risk" if r["state"] == "scored" else r["state"].replace("_", " ")
        _push("real", "Buyer scan", f"{label} · {sid}", lvl, r.get("domain") or r.get("input_url"), real=True)


def _tick():
    """Create the events that 'happened' since the last call (max 6 per call)."""
    now = time.time()
    sites = overview()["all_sites"]
    if _STATE["started"] is None:
        _real_scans()
        _STATE["started"] = now
        _STATE.update(checks=118, high=37, found=len(sites))
        for _ in range(8):
            if sites and _RNG.random() < 0.4:
                _discovery(_RNG, sites)
            else:
                _demo_pipeline(_RNG)
        _STATE["last"] = now
        return
    _real_scans()
    steps = min(6, int((now - _STATE["last"]) / EVERY_S))
    for _ in range(steps):
        if sites and _RNG.random() < 0.35:
            _discovery(_RNG, sites)
        else:
            _demo_pipeline(_RNG)
    if steps:
        _STATE["last"] = now


def _series():
    """Checks per minute for the last 30 minutes (earlier minutes are a demo baseline)."""
    now = time.time()
    rng = random.Random(int(now // 60))
    base = [max(1, round(4 + 3 * __import__("math").sin(i / 4) + rng.random() * 3)) for i in range(30)]
    for ev in _EVENTS:
        if ev["kind"] in ("verdict", "real"):
            m = int((now - ev["ts"]) // 60)
            if 0 <= m < 30:
                base[29 - m] += 1
    return base


def feed(after: int = 0) -> dict:
    """New events after an id, plus counters and the per-minute series."""
    _tick()
    new = [e for e in _EVENTS if e["id"] > after]
    return {"events": new[-40:], "last_id": _STATE["next_id"] - 1, "series": _series(),
            "stats": {"checks": _STATE["checks"], "high": _STATE["high"], "watch": _STATE["found"],
                      "agents": 5, "uptime_min": round((time.time() - (_STATE["started"] or time.time())) / 60)},
            "server_time": _now().strftime("%H:%M:%S")}
