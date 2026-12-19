"""Tests for the Similarity Engine and the network graph (D-39)."""
from fastapi.testclient import TestClient

from backend.dashboard import overview
from backend.main import app
from backend.network import build, campaigns
from backend.similarity import combine, compare, name_diff, pair_list, phash_bits, url_similarity, verdict


def fresh(logged_in=False):
    """New client so cookies do not leak between tests."""
    c = TestClient(app)
    if logged_in:
        c.cookies.set("demo_admin", "1")
    return c


def test_combine_weights():
    assert combine({"url": 1, "visual": 1, "structure": 1, "content": 1}) == 100
    assert combine({"url": 0, "visual": 0, "structure": 0, "content": 0}) == 0
    assert combine({"url": 0.95, "visual": 0.86, "structure": 0.81, "content": 0.78}) == 85


def test_verdict_bands():
    assert verdict(70) == "high" and verdict(69) == "medium" and verdict(40) == "medium" and verdict(39) == "low"


def test_url_similarity_real():
    assert url_similarity("pksapphire.online", "sapphireonline.pk") >= 0.9
    assert url_similarity("daraz.pk", "khaadi.com") < 0.4


def test_phash_flip_count():
    a, b = phash_bits("x", 9)
    assert len(a) == 64 and sum(i != j for i, j in zip(a, b)) == 9


def test_name_diff_marks_changes():
    left, right = name_diff("pksapphire.online", "sapphireonline.pk")
    assert ("pk", "changed") in left and ("sapphire", "same") in right


def test_compare_pairs():
    assert len(pair_list()) >= 5
    assert compare("pksapphire.online")["verdict"] == "high"
    assert compare("daraz.pk")["verdict"] == "low"
    assert compare("unknown.example") is None


def test_campaigns_need_all_three():
    rows = [{"domain": "a", "host": "H", "registrar": "R", "ns": "N", "target": "X"},
            {"domain": "b", "host": "H", "registrar": "R", "ns": "N", "target": "Y"},
            {"domain": "c", "host": "H", "registrar": "R2", "ns": "N", "target": "Z"}]
    out = campaigns(rows)
    assert len(out) == 1 and out[0]["members"] == ["a", "b"]


def test_platform_sites_not_a_campaign():
    rows = [{"domain": d, "host": "Shopify, Inc.", "registrar": "(platform sub-site)", "ns": "s", "target": "X"} for d in "ab"]
    assert campaigns(rows) == []


def test_network_graph_shape():
    g = build(overview()["all_sites"])
    assert g["counts"]["domains"] == 37
    assert g["campaigns"] and len(g["campaigns"][0]["members"]) >= 5
    for n in g["nodes"]:
        assert 0 <= n["x"] <= 1000 and 0 <= n["y"] <= 640


def test_similarity_page_public():
    c = fresh()
    r = c.get("/similarity")
    assert r.status_code == 200 and "Similarity" in r.text and "Demo" in r.text
    assert c.get("/similarity?c=daraz.pk").status_code == 200
    assert c.get("/similarity?c=nonsense").status_code == 200


def test_network_needs_login():
    assert fresh().get("/network", follow_redirects=False).status_code == 303
    r = fresh(True).get("/network")
    assert r.status_code == 200 and "Campaign 1" in r.text


def test_report_has_similarity_tab():
    r = fresh().get("/scan?url=pksapphire.online")
    assert r.status_code == 200 and 'id="tab-sim"' in r.text and "/similarity?c=pksapphire.online" in r.text


def test_no_banned_words_on_new_pages():
    for path in ("/similarity", "/network"):
        text = fresh(True).get(path).text.lower()
        for w in ("fake", "scam", "fraud"):
            assert w not in text, (path, w)


def test_demo_screenshots_exist_and_official_has_no_marks():
    from backend.config import FRONTEND_DIR
    from backend.similarity import screenshot
    for d in ("pksapphire.online", "sapphireonline.pk", "glowlawn-sale.shop", "daraz.pk"):
        s = screenshot(d)
        assert s and (FRONTEND_DIR / "static" / s["img"].replace("/static/", "")).exists()
    assert screenshot("sapphireonline.pk")["marks"] == []
    assert len(screenshot("pksapphire.online")["marks"]) >= 4


def test_visual_computed_from_screenshots():
    r = compare("pksapphire.online")
    assert r["img"] and len(r["hash_a"]) == 64 and r["scores"]["visual"] == round(1 - r["hamming"] / 64, 2)


def test_report_screenshot_tab_shows_image():
    r = fresh().get("/scan?url=glowlawn-sale.shop")
    assert "/static/img/demo/glowlawn-sale_shop.jpg" in r.text and 'class="mark"' in r.text
