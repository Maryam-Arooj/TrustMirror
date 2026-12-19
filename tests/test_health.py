"""API and orchestrator tests on stubs (no network)."""
from fastapi.testclient import TestClient

from backend.main import app
from backend.orchestrator import check_url

client = TestClient(app)
SHAPE = {"state", "score", "level", "breakdown", "reasons_en", "reasons_ur",
         "official_link", "disclaimer_en", "disclaimer_ur"}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_api_check_returns_final_shape():
    r = client.post("/api/check", json={"url": "https://pksapphire.online"})
    assert r.status_code == 200
    assert SHAPE <= set(r.json())


def test_official_site_and_url_normalisation():
    a = check_url("sapphireonline.pk/")
    b = check_url("https://www.sapphireonline.pk")
    assert a["state"] == b["state"] == "official"
    assert a["level"] == "Low" and a["brand"] == "Sapphire"


def test_invalid_urls_never_crash():
    for bad in ["", "not a url", "ftp://x.com", "http://127.0.0.1", "localhost", None]:
        assert check_url(bad)["state"] == "invalid_url"


def test_orchestrator_runs_end_to_end_on_stubs():
    r = check_url("some-unknown-shop.pk")
    assert r["state"] == "not_enough_data"   # stubs return unknown until P04
    assert len(r["breakdown"]) == 9


def test_no_banned_words_in_output():
    import json
    text = json.dumps(check_url("pksapphire.online")).lower()
    for word in ("fake", "scam", "fraud"):
        assert word not in text
