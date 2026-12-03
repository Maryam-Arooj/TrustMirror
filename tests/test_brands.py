"""brands.csv validation (PHASE_01): 10 brands, >=1 official domain, >=3 keywords each."""
from backend.brands import load_brands


def test_brands_csv():
    brands = load_brands()
    assert len(brands) == 10
    for b in brands:
        assert len(b["official_domains"]) >= 1, b["brand"]
        assert len(b["keywords"]) >= 3, b["brand"]
