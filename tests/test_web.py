"""Web app (D-35 demo, dark design): every page opens, every result state shows, RESULT_RULES wording holds."""
import re

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.orchestrator import check_url

BANNED = re.compile(r"\b(fake|scam|fraud)\b", re.I)
DISCLAIMER = "not a legal judgment"


def banned(html: str):
    """Banned words in the page text (web addresses of evidence links are not our wording)."""
    return BANNED.search(re.sub(r"https?://[^\s\"'<>]+", "", html))


def fresh():
    """New client with its own cookies (English, logged out)."""
    return TestClient(app)


@pytest.mark.parametrize("url, state, score, level", [
    ("pksapphire.online", "scored", 87, "High"),
    ("glowlawn-sale.shop", "scored", 100, "High"),
    ("daraz.pk", "scored", 13, "Low"),
    ("sapphireonline.pk", "official", None, "Low"),
    ("wikipedia.org", "not_a_shop", None, None),
    ("newstylehub.pk", "not_enough_data", None, None),
    ("slowshop.pk", "unreachable", None, None),
    ("abc-xyz-123", "invalid_url", None, None),
])
def test_demo_results_match_the_formula(url, state, score, level):
    r = check_url(url)
    assert (r["state"], r["score"], r["level"]) == (state, score, level)


def test_confidence_and_passed_checks():
    r = check_url("pksapphire.online")
    assert r["confidence"] == 67 and r["known_checks"] == 6
    assert len(check_url("daraz.pk")["passed"]) == 7


def test_brand_copy_shows_official_site_and_non_brand_does_not():
    assert check_url("pksapphire.online")["official_link"] == "https://sapphireonline.pk"
    assert check_url("glowlawn-sale.shop")["official_link"] is None


@pytest.mark.parametrize("url", ["pksapphire.online", "sapphireonline.pk", "wikipedia.org", "newstylehub.pk",
                                 "slowshop.pk", "abc-xyz-123", "", "glowlawn-sale.shop", "daraz.pk", "random-shop.pk"])
def test_every_input_gives_a_report(url):
    c = fresh()
    res = c.get("/scan", params={"url": url})
    assert res.status_code == 200 and "/report/TM-" in str(res.url)
    assert not banned(res.text) and DISCLAIMER in res.text


def test_report_details():
    html = fresh().get("/scan", params={"url": "pksapphire.online"}).text
    assert "Demo data" in html and "100 × 65 ÷ 75 = <b>87</b>" in html
    assert "copies the name of Sapphire" in html and "Export PDF" in html and "NameSilo" in html


def test_official_site_never_gets_demo_badge_or_warning():
    html = fresh().get("/scan", params={"url": "https://www.sapphireonline.pk/"}).text
    assert "Verified official site of Sapphire" in html
    assert "badge--demo" not in html and "copies the name" not in html


@pytest.mark.parametrize("path", ["/", "/?lang=ur", "/history", "/about", "/about?lang=ur", "/review", "/login", "/offline"])
def test_pages_open_and_follow_wording_rules(path):
    res = fresh().get(path)
    assert res.status_code == 200 and not banned(res.text)
    assert DISCLAIMER in res.text or "qanooni faisla nahi" in res.text


def test_old_result_links_still_work():
    res = fresh().get("/result?url=daraz.pk")
    assert res.status_code == 200 and "/report/" in str(res.url)


def test_language_toggle():
    assert "Shop check karein" in fresh().get("/?lang=ur").text


def test_brand_pages_need_demo_login():
    c = fresh()
    assert c.get("/dashboard", follow_redirects=False).status_code == 303
    assert c.get("/domains", follow_redirects=False).status_code == 303
    c.post("/login", data={"email": "a@b.pk", "password": "x", "next": "/domains"})
    for path in ("/dashboard", "/domains", "/domains?brand=sapphire"):
        res = c.get(path)
        assert res.status_code == 200 and not banned(res.text)


def test_login_never_redirects_off_site():
    res = fresh().post("/login", data={"next": "//evil.example"}, follow_redirects=False)
    assert res.headers["location"] == "/dashboard"


def test_share_target_finds_link_in_text():
    res = fresh().get("/share?text=dekho pksapphire.online sale", follow_redirects=False)
    assert res.status_code == 303 and "url=pksapphire.online" in res.headers["location"]


def test_review_form_submits():
    res = fresh().post("/review", data={"domain": "x.pk", "name": "A", "email": "a@b.pk", "message": "hi"})
    assert res.status_code == 200 and "Request received" in res.text


def test_pwa_files():
    c = fresh()
    assert c.get("/manifest.webmanifest").json()["share_target"]["action"] == "/share"
    assert c.get("/sw.js").status_code == 200
