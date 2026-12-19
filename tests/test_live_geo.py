"""Live monitor and maps (D-38): real distance maths, honest demo feed, pages behind demo login."""
import re

from fastapi.testclient import TestClient

from backend.geo import km, map_points, report_geo, xy
from backend.live import feed
from backend.main import app
from backend.orchestrator import check_url

BANNED = re.compile(r"\b(fake|scam|fraud)\b", re.I)


def test_haversine_distance_is_real():
    assert 11_500 < km((39.04, -77.49), (31.55, 74.34)) < 11_800   # Ashburn -> Lahore
    assert km((24.86, 67.01), (24.86, 67.01)) == 0


def test_map_projection_corners():
    assert xy(90, -180) == (0, 0) and xy(-90, 180) == (1000, 500)


def test_report_location_for_brand_copy():
    g = report_geo(check_url("pksapphire.online"))
    assert g["server"]["country"] == "United States" and g["brand"]["city"] == "Lahore" and g["km"] > 10_000


def test_official_site_has_no_server_arc():
    g = report_geo(check_url("sapphireonline.pk"))
    assert g["official"] and g["arc"] is None


def test_map_points_cover_all_collected_domains():
    from backend.dashboard import overview
    sites = overview()["all_sites"]
    m = map_points(sites)
    assert len(m["points"]) == len(sites) and m["hubs"]


def test_live_feed_is_honest_and_clean():
    f = feed(0)
    assert f["events"] and f["stats"]["agents"] == 5 and len(f["series"]) == 30
    for e in f["events"]:
        assert not BANNED.search(e["text"])
        if e["agent"] == "Risk Judge" and "Score" in e["text"]:
            assert e["domain"] in {"pksapphire.online", "glowlawn-sale.shop", "daraz.pk"}   # only demo sites get scores


def test_live_and_map_pages_need_login():
    c = TestClient(app)
    for path in ("/live", "/map"):
        assert c.get(path, follow_redirects=False).status_code == 303
    assert c.get("/api/live").status_code == 401
    c.post("/login", data={"email": "a", "password": "b", "next": "/live"})
    for path in ("/live", "/map"):
        res = c.get(path)
        assert res.status_code == 200 and not BANNED.search(re.sub(r"https?://\S+", "", res.text))
    assert c.get("/api/live?after=0").json()["events"]


def test_report_has_location_tab():
    html = TestClient(app).get("/scan", params={"url": "pksapphire.online"}).text
    assert 'id="p-geo"' in html and "km" in html and "Lahore" in html
