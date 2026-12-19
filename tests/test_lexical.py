"""Lexical analysis (real): brand similarity and name patterns."""
import pytest

from backend.lexical import analyze


@pytest.mark.parametrize("host, brand, min_sim, factor", [
    ("pksapphire.online", "Sapphire", 90, "brand_keyword"),
    ("junaidjamshd.com", "J. Junaid Jamshed", 90, "typo"),
    ("nishatlinin.com", "Nishat Linen", 85, "typo"),
    ("khaadisales.myshopify.com", "Khaadi", 80, "platform"),
    ("bonanzasatrangionline.shop", "Bonanza Satrangi", 85, "cheap_tld"),
])
def test_copies_are_close_to_their_brand(host, brand, min_sim, factor):
    a = analyze(host)
    assert a["closest_brand"] == brand and a["similarity"] >= min_sim
    assert factor in [f["key"] for f in a["factors"]]


@pytest.mark.parametrize("host", ["daraz.pk", "wikipedia.org", "glowlawn-sale.shop"])
def test_unrelated_sites_are_not_tied_to_a_brand(host):
    a = analyze(host)
    assert a["similarity"] < 80
    assert "brand_keyword" not in [f["key"] for f in a["factors"]]


def test_never_crashes():
    assert analyze("")["factors"] == [] or isinstance(analyze("")["factors"], list)
