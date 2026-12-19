"""Locations for the map views: where a shop's server is, where the real brand is, and the distance.

Distance uses the real haversine formula. In demo mode (D-35) the hosting locations of collected
domains are DEMO values chosen from typical low-cost hosts; real IP geolocation is connected in P04.
"""
import hashlib
from math import asin, cos, radians, sin, sqrt

# Hosting places used on the maps (city-level points, rounded).
PLACES = {
    "United States": {"city": "Ashburn, VA", "lat": 39.04, "lon": -77.49},
    "Canada": {"city": "Montreal", "lat": 45.50, "lon": -73.57},
    "Lithuania": {"city": "Vilnius", "lat": 54.69, "lon": 25.28},
    "Germany": {"city": "Frankfurt", "lat": 50.11, "lon": 8.68},
    "Netherlands": {"city": "Amsterdam", "lat": 52.37, "lon": 4.90},
    "France": {"city": "Roubaix", "lat": 50.69, "lon": 3.18},
    "Singapore": {"city": "Singapore", "lat": 1.35, "lon": 103.82},
    "United Kingdom": {"city": "London", "lat": 51.51, "lon": -0.13},
    "United Arab Emirates": {"city": "Dubai", "lat": 25.20, "lon": 55.27},
    "Hong Kong": {"city": "Hong Kong", "lat": 22.32, "lon": 114.17},
    "Pakistan": {"city": "Karachi", "lat": 24.86, "lon": 67.01},
}

# Where each brand is based (head-office city, public information; approximate point).
BRAND_HQ = {
    "Khaadi": "Karachi", "Sapphire": "Lahore", "Gul Ahmed": "Karachi", "J. Junaid Jamshed": "Karachi",
    "Alkaram Studio": "Karachi", "Limelight": "Lahore", "Maria B": "Lahore", "Bonanza Satrangi": "Lahore",
    "Nishat Linen": "Lahore", "Sana Safinaz": "Karachi",
}
CITIES = {"Karachi": (24.86, 67.01), "Lahore": (31.55, 74.34)}

# Demo hosting profiles for collected domains (typical hosts of low-cost shop sites).
HOSTS = [
    ("Hostinger International", "Lithuania"), ("Namecheap, Inc.", "United States"),
    ("Hetzner Online", "Germany"), ("OVH SAS", "France"), ("DigitalOcean", "Singapore"),
    ("Cloudflare (proxy)", "United States"), ("Contabo GmbH", "Germany"), ("Alibaba Cloud", "Hong Kong"),
]
PLATFORM_HOST = {"Shopify": ("Shopify, Inc.", "Canada"), "Wix": ("Wix.com", "United States")}


def km(a, b) -> int:
    """Great-circle distance in km between two (lat, lon) points (haversine)."""
    lat1, lon1, lat2, lon2 = map(radians, (a[0], a[1], b[0], b[1]))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return round(2 * 6371 * asin(sqrt(h)))


def xy(lat: float, lon: float):
    """Equirectangular map position on the 1000 x 500 world map."""
    return round((lon + 180) / 360 * 1000, 1), round((90 - lat) / 180 * 500, 1)


# Where to put each label on the map so neighbours do not overlap: (dx, dy, anchor).
LABELS = {"Germany": (-8, -14, "end"), "France": (-12, 18, "end"), "Netherlands": (-10, -10, "end"),
          "Lithuania": (8, -6, "start"), "United States": (-12, 4, "end"), "Canada": (-6, -12, "end"),
          "United Kingdom": (-10, -8, "end"), "Hong Kong": (12, 4, "start"), "Singapore": (12, 4, "start"),
          "United Arab Emirates": (-10, 14, "end")}


def place(country: str):
    """Map point for a hosting country, or None."""
    p = PLACES.get(country)
    if not p:
        return None
    x, y = xy(p["lat"], p["lon"])
    dx, dy, anchor = LABELS.get(country, (0, -12, "middle"))
    return {"country": country, "city": p["city"], "lat": p["lat"], "lon": p["lon"], "x": x, "y": y,
            "lx": x + dx, "ly": y + dy, "anchor": anchor}


def brand_point(brand: str | None):
    """Map point for a brand's home city (Pakistan)."""
    city = BRAND_HQ.get(brand or "", "Karachi")
    lat, lon = CITIES[city]
    x, y = xy(lat, lon)
    return {"country": "Pakistan", "city": city, "lat": lat, "lon": lon, "x": x, "y": y, "brand": brand}


def demo_host(domain: str, platform: str | None = None, source: str | None = None):
    """Stable demo hosting provider and country for a collected domain (D-35, replaced in P04).

    The .shop clones reported by Jacana are kept together, because Jacana itself reports them as
    one known network of copied stores.
    """
    if platform in PLATFORM_HOST:
        return PLATFORM_HOST[platform]
    if source == "Jacana" and domain.endswith(".shop"):
        return ("Cloudflare (proxy)", "United States")
    i = int(hashlib.sha256(domain.encode()).hexdigest(), 16) % len(HOSTS)
    return HOSTS[i]


def arc(a: dict, b: dict) -> str:
    """SVG path of a curved line between two map points."""
    mx, my = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2
    lift = max(18.0, abs(a["x"] - b["x"]) * 0.22)
    return f"M{a['x']},{a['y']} Q{mx},{my - lift} {b['x']},{b['y']}"


def report_geo(result: dict):
    """Location view for one report: server point, brand point, distance, arc. None if unknown."""
    server = (result.get("intel") or {}).get("server") or {}
    country = server.get("country")
    if result.get("state") == "official":
        bp = brand_point(result.get("brand"))
        return {"server": None, "brand": bp, "km": None, "arc": None, "official": True}
    if not country:
        return None
    sp = place(country)
    if not sp:
        return None
    bp = brand_point(result.get("brand")) if result.get("brand") else brand_point(None) | {"brand": None, "city": "Pakistan (buyers)"}
    return {"server": sp | {"isp": server.get("isp"), "ip": server.get("ip")}, "brand": bp,
            "km": km((sp["lat"], sp["lon"]), (bp["lat"], bp["lon"])), "arc": arc(sp, bp), "official": False}


def map_points(sites: list) -> dict:
    """All collected domains on the threat map, grouped by hosting country (demo hosting)."""
    points, by_country = [], {}
    for s in sites:
        isp, country = demo_host(s["domain"], s.get("platform"), s.get("source"))
        p = place(country)
        target = s.get("target") or ""
        bp = brand_point(target if target in BRAND_HQ else None)
        points.append({"domain": s["domain"], "target": target, "status": s["status"], "isp": isp,
                       "country": country, "x": p["x"], "y": p["y"], "arc": arc(p, bp),
                       "km": km((p["lat"], p["lon"]), (bp["lat"], bp["lon"]))})
        by_country[country] = by_country.get(country, 0) + 1
    hubs = [place(c) | {"n": n} for c, n in sorted(by_country.items(), key=lambda kv: -kv[1])]
    origins = [brand_point(b) for b in ("Sapphire", "Khaadi")]  # Lahore and Karachi
    return {"points": points, "hubs": hubs, "origins": origins,
            "avg_km": round(sum(p["km"] for p in points) / len(points)) if points else 0,
            "abroad": sum(1 for p in points if p["country"] != "Pakistan")}
