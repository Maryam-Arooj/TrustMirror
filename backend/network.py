"""Suspicious website network discovery (D-39): which collected domains share infrastructure.

Real now: the graph, the campaign-finding algorithm (union-find on shared hosting + registrar +
nameserver) and the force-directed layout. Demo now: the infrastructure values of collected domains
(hosting, registrar, nameserver) until real DNS/WHOIS look-ups run in P04.
"""
import hashlib
import math
import random

from backend.geo import demo_host

NS_OF = {"Hostinger International": "ns1.dns-parking.com", "Namecheap, Inc.": "dns1.registrar-servers.com",
         "Hetzner Online": "ns1.your-server.de", "OVH SAS": "dns200.anycast.me", "DigitalOcean": "ns1.digitalocean.com",
         "Cloudflare (proxy)": "*.ns.cloudflare.com", "Contabo GmbH": "ns1.contabo.net", "Alibaba Cloud": "dns9.hichina.com",
         "Shopify, Inc.": "shops.myshopify.com", "Wix.com": "ns0.wixdns.net"}
REGISTRARS = ["NameSilo, LLC", "Namecheap, Inc.", "Hostinger Operations", "GoDaddy.com, LLC", "Dynadot, LLC"]


def demo_infra(domain: str, platform=None, source=None) -> dict:
    """Stable demo hosting, registrar and nameserver for a collected domain."""
    isp, country = demo_host(domain, platform, source)
    if source == "Jacana" and domain.endswith(".shop"):
        return {"host": isp, "country": country, "registrar": "Gname.com Pte. Ltd.", "ns": "*.ns.cloudflare.com"}
    if domain.endswith(".pk"):
        reg = "PKNIC"
    elif platform:
        reg = "(platform sub-site)"
    else:
        i = int(hashlib.sha256(("reg" + domain).encode()).hexdigest(), 16) % len(REGISTRARS)
        reg = REGISTRARS[i]
    return {"host": isp, "country": country, "registrar": reg, "ns": NS_OF.get(isp, "unknown")}


class _UF:
    """Union-find (disjoint sets) used to group domains into campaigns."""
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, i):
        """Root of i with path halving."""
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def union(self, a, b):
        """Join two sets."""
        self.p[self.find(a)] = self.find(b)


def campaigns(rows: list) -> list:
    """Groups of >= 2 domains that share the same hosting AND registrar AND nameserver."""
    uf, key_first = _UF(len(rows)), {}
    for i, r in enumerate(rows):
        if r["registrar"] == "(platform sub-site)":
            continue   # thousands of honest shops share Shopify/Wix, so that is not a signal
        key = (r["host"], r["registrar"], r["ns"])
        if key in key_first:
            uf.union(i, key_first[key])
        else:
            key_first[key] = i
    groups = {}
    for i in range(len(rows)):
        groups.setdefault(uf.find(i), []).append(i)
    out = [g for g in groups.values() if len(g) >= 2]
    out.sort(key=len, reverse=True)
    return [{"id": n + 1, "members": [rows[i]["domain"] for i in g], "host": rows[g[0]]["host"],
             "registrar": rows[g[0]]["registrar"], "ns": rows[g[0]]["ns"],
             "brands": sorted({rows[i]["target"] for i in g})} for n, g in enumerate(out)]


def _layout(nodes, edges, w=1000, h=640, iters=420, seed=7):
    """Fruchterman-Reingold force-directed layout with a fixed seed (same picture every time)."""
    rng = random.Random(seed)
    pos = {n["id"]: [rng.uniform(0.2, 0.8) * w, rng.uniform(0.2, 0.8) * h] for n in nodes}
    k = math.sqrt(w * h / max(len(nodes), 1)) * 0.62
    t = w / 9
    ids = [n["id"] for n in nodes]
    for _ in range(iters):
        disp = {i: [0.0, 0.0] for i in ids}
        for a_i, a in enumerate(ids):
            for b in ids[a_i + 1:]:
                dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
                d = math.hypot(dx, dy) or 0.01
                f = k * k / d
                disp[a][0] += dx / d * f; disp[a][1] += dy / d * f
                disp[b][0] -= dx / d * f; disp[b][1] -= dy / d * f
        for a, b in edges:
            dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
            d = math.hypot(dx, dy) or 0.01
            f = d * d / k
            disp[a][0] -= dx / d * f; disp[a][1] -= dy / d * f
            disp[b][0] += dx / d * f; disp[b][1] += dy / d * f
        for i in ids:
            dx, dy = disp[i]
            d = math.hypot(dx, dy) or 0.01
            pos[i][0] += dx / d * min(d, t); pos[i][1] += dy / d * min(d, t)
            pos[i][0] += (w / 2 - pos[i][0]) * 0.01; pos[i][1] += (h / 2 - pos[i][1]) * 0.01
        t *= 0.985
    xs = [p[0] for p in pos.values()]; ys = [p[1] for p in pos.values()]
    sx, sy = (w - 80) / ((max(xs) - min(xs)) or 1), (h - 70) / ((max(ys) - min(ys)) or 1)
    return {i: (round(40 + (p[0] - min(xs)) * sx, 1), round(35 + (p[1] - min(ys)) * sy, 1)) for i, p in pos.items()}


_CACHE = {}


def build(sites: list) -> dict:
    """Graph of domains, brands and shared infrastructure (cached: the layout takes ~0.5 s)."""
    key = tuple((s["domain"], s["status"]) for s in sites)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = _build(sites)
    return _CACHE[key]


def _build(sites: list) -> dict:
    """Build the graph, campaigns and layout."""
    rows = []
    for s in sites:
        inf = demo_infra(s["domain"], s.get("platform"), s.get("source"))
        rows.append({"domain": s["domain"], "target": s["target"], "status": s["status"], "source": s["source"], **inf})
    nodes, edges, seen = [], [], set()

    def add(nid, kind, label):
        """Add a node once."""
        if nid not in seen:
            seen.add(nid)
            nodes.append({"id": nid, "kind": kind, "label": label})

    for r in rows:
        add("d:" + r["domain"], "domain-" + r["status"], r["domain"])
        if r["target"] and r["target"] != "No brand":
            add("b:" + r["target"], "brand", r["target"]); edges.append(("d:" + r["domain"], "b:" + r["target"]))
        add("h:" + r["host"], "host", r["host"]); edges.append(("d:" + r["domain"], "h:" + r["host"]))
        if r["registrar"] not in ("(platform sub-site)",):
            add("r:" + r["registrar"], "registrar", r["registrar"]); edges.append(("d:" + r["domain"], "r:" + r["registrar"]))
    pos = _layout(nodes, edges)
    deg = {}
    for a, b in edges:
        deg[a] = deg.get(a, 0) + 1; deg[b] = deg.get(b, 0) + 1
    for n in nodes:
        n["x"], n["y"] = pos[n["id"]]
        n["deg"] = deg.get(n["id"], 0)
    camps = campaigns(rows)
    member_of = {d: c["id"] for c in camps for d in c["members"]}
    for n in nodes:
        if n["id"].startswith("d:"):
            n["campaign"] = member_of.get(n["label"])
    by_id = {n["id"]: n for n in nodes}
    lines = [{"a": a, "b": b, "x1": by_id[a]["x"], "y1": by_id[a]["y"], "x2": by_id[b]["x"], "y2": by_id[b]["y"],
              "kind": by_id[b]["kind"]} for a, b in edges]
    return {"nodes": nodes, "edges": lines, "campaigns": camps, "rows": rows,
            "counts": {"domains": len(rows), "hosts": sum(n["kind"] == "host" for n in nodes),
                       "registrars": sum(n["kind"] == "registrar" for n in nodes),
                       "brands": sum(n["kind"] == "brand" for n in nodes), "campaigns": len(camps),
                       "in_campaigns": sum(len(c["members"]) for c in camps)}}
