"""Web pages (Jinja2). The backend only prepares data; frontend/templates decide the look (D-34)."""
import json
from urllib.parse import quote, urlencode

from fastapi import APIRouter, Form, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from backend import config
from backend.dashboard import overview
from backend.demo import demo_examples
from backend.geo import map_points, report_geo
from backend.history import all_scans, get_scan, new_scan, seed_demo
from backend.live import feed
from backend.network import build as build_network
from backend.similarity import THRESHOLDS, WEIGHTS, compare, for_report, pair_list, screenshot
from backend.scoring.rules import CHECKS
from backend.url_utils import normalise

router = APIRouter()
templates = Jinja2Templates(directory=str(config.FRONTEND_DIR / "templates"))
STRINGS = json.loads((config.FRONTEND_DIR / "i18n" / "strings.json").read_text(encoding="utf-8"))
LANGS = ("en", "ur")
EXAMPLES = ["pksapphire.online", "glowlawn-sale.shop", "daraz.pk", "sapphireonline.pk",
            "wikipedia.org", "newstylehub.pk", "slowshop.pk", "abc-xyz-123"]


def _lang(request: Request) -> str:
    """Language from ?lang=, else cookie, else English."""
    q = request.query_params.get("lang")
    if q in LANGS:
        return q
    c = request.cookies.get("lang")
    return c if c in LANGS else "en"


def render(request: Request, name: str, ctx: dict | None = None, status: int = 200):
    """Render a template with the language helper t() and remember the language in a cookie."""
    lang = _lang(request)
    idx = LANGS.index(lang)

    def t(key, **kw):
        """Translated UI text."""
        pair = STRINGS.get(key)
        text = pair[idx] if pair else key
        return text.format(**kw) if kw else text

    def lang_url(code):
        """Same page in another language."""
        params = dict(request.query_params)
        params["lang"] = code
        return request.url.path + "?" + urlencode(params)

    def thumb(domain):
        """Small demo screenshot of a domain, if there is one."""
        return (screenshot(domain or "") or {}).get("thumb")

    base = {"t": t, "thumb": thumb, "lang_url": lang_url, "lang": lang, "path": request.url.path, "query": request.url.query,
            "checks": CHECKS, "weights": config.WEIGHTS, "demo_mode": config.DEMO_MODE, "logged_in": request.cookies.get("demo_admin") == "1"}
    response = templates.TemplateResponse(request, name, {**base, **(ctx or {})}, status_code=status)
    if request.query_params.get("lang") in LANGS:
        response.set_cookie("lang", lang, max_age=60 * 60 * 24 * 365, samesite="lax")
    return response


def _logged_in(request: Request) -> bool:
    """Demo brand-team session cookie."""
    return request.cookies.get("demo_admin") == "1"


@router.get("/")
def home(request: Request, url: str = "", shared: int = 0):
    """Scan page with the URL box."""
    seed_demo(EXAMPLES[:4])
    return render(request, "home.html", {"examples": EXAMPLES, "prefill": url, "shared": bool(shared),
                                         "recent": all_scans()[:5], "demo_hosts": demo_examples()})


@router.get("/scan")
def scan(url: str = ""):
    """Run a check, store it, and open its report."""
    result = new_scan(url)
    return RedirectResponse(f"/report/{result['scan_id']}", status_code=303)


@router.get("/result")
def result_legacy(url: str = ""):
    """Old link format: /result?url=... -> new scan."""
    return RedirectResponse("/scan?url=" + quote(url), status_code=303)


@router.get("/report/{scan_id}")
def report(request: Request, scan_id: str):
    """Security report for one scan."""
    data = get_scan(scan_id)
    if data is None:
        return RedirectResponse("/history", status_code=303)
    share_url = str(request.base_url).rstrip("/") + "/scan?url=" + quote(data.get("input_url") or "")
    return render(request, "report.html", {"r": data, "share_url": share_url, "geo": report_geo(data),
                                           "sim": for_report(data.get("domain") or ""),
                                           "shot": screenshot(data.get("domain") or "") if data.get("demo") or data.get("state") == "official" else None})


@router.get("/history")
def history(request: Request):
    """All scans in this session of the server."""
    seed_demo(EXAMPLES[:4])
    return render(request, "history.html", {"scans": all_scans()})


@router.get("/share")
def share_target(url: str = "", text: str = "", title: str = ""):
    """Android share target: find a link in what was shared and open home with it."""
    found = ""
    for part in (url, text, title):
        for word in (part or "").split():
            host, _ = normalise(word)
            if host:
                found = word
                break
        if found:
            break
    return RedirectResponse("/?shared=1&url=" + quote(found), status_code=303)


@router.get("/about")
def about(request: Request):
    """Method, checks, limitations and safeguards."""
    from backend import config as c
    return render(request, "about.html", {"weights": c.WEIGHTS})


@router.get("/review")
def review_form(request: Request, domain: str = ""):
    """Shop owner review request form."""
    return render(request, "review.html", {"domain": domain})


@router.post("/review")
def review_submit(request: Request, domain: str = Form(""), name: str = Form(""),
                  email: str = Form(""), message: str = Form("")):
    """Demo: nothing is stored (GUIDELINES: no personal data)."""
    return render(request, "review_done.html", {"domain": domain[:200]})


@router.get("/login")
def login_form(request: Request, next: str = "/dashboard"):
    """Demo login for brand teams."""
    return render(request, "login.html", {"next": next})


@router.post("/login")
def login_submit(email: str = Form(""), password: str = Form(""), next: str = Form("/dashboard")):
    """Demo: any input logs in."""
    target = next if next.startswith("/") and not next.startswith("//") else "/dashboard"
    resp = RedirectResponse(target, status_code=303)
    resp.set_cookie("demo_admin", "1", max_age=60 * 60 * 8, samesite="lax")
    return resp


@router.get("/logout")
def logout():
    """End the demo session."""
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie("demo_admin")
    return resp


@router.get("/dashboard")
def dashboard(request: Request):
    """Brand-team dashboard (needs demo login)."""
    if not _logged_in(request):
        return RedirectResponse("/login?next=/dashboard", status_code=303)
    return render(request, "dashboard.html", {"o": overview()})


@router.get("/domains")
def domains(request: Request, brand: str = ""):
    """Impersonating domains table with filters and detail panel."""
    if not _logged_in(request):
        return RedirectResponse("/login?next=/domains", status_code=303)
    return render(request, "domains.html", {"o": overview(), "brand_filter": brand})


@router.get("/live")
def live(request: Request):
    """Live monitor (simulated feed in demo mode, D-38)."""
    if not _logged_in(request):
        return RedirectResponse("/login?next=/live", status_code=303)
    return render(request, "live.html", {"m": map_points(overview()["all_sites"])})


@router.get("/api/live")
def api_live(request: Request, after: int = 0):
    """New live events after an id (polled every few seconds by the live page)."""
    if not _logged_in(request):
        return JSONResponse({"error": "login required"}, status_code=401)
    return feed(after)


@router.get("/map")
def threat_map(request: Request):
    """Threat map: where collected domains are hosted vs where the brands are."""
    if not _logged_in(request):
        return RedirectResponse("/login?next=/map", status_code=303)
    o = overview()
    return render(request, "map.html", {"m": map_points(o["all_sites"]), "o": o})


@router.get("/similarity")
def similarity(request: Request, c: str = ""):
    """Similarity Engine: compare a suspicious website with the brand's official website (D-39)."""
    pairs = pair_list()
    chosen = compare(c) if c else None
    if chosen is None and pairs:
        chosen = compare(pairs[0][0])
    return render(request, "similarity.html", {"s": chosen, "pairs": pairs, "W": WEIGHTS, "TH": THRESHOLDS})


@router.get("/network")
def network(request: Request):
    """Suspicious website network: shared infrastructure and campaigns (D-39)."""
    if not _logged_in(request):
        return RedirectResponse("/login?next=/network", status_code=303)
    return render(request, "network.html", {"g": build_network(overview()["all_sites"])})


@router.get("/brands")
@router.get("/brands/{brand_slug}")
def brands_legacy(brand_slug: str = ""):
    """Old dashboard links."""
    return RedirectResponse("/domains?brand=" + brand_slug if brand_slug else "/dashboard", status_code=303)


@router.get("/offline")
def offline(request: Request):
    """Shown by the service worker when there is no internet."""
    return render(request, "offline.html")


@router.get("/sw.js")
def service_worker():
    """Service worker must be served from the site root to control all pages."""
    return FileResponse(config.FRONTEND_DIR / "static" / "js" / "sw.js", media_type="application/javascript")


@router.get("/manifest.webmanifest")
def manifest():
    """PWA manifest (Add to Home Screen + Android share target)."""
    return FileResponse(config.FRONTEND_DIR / "static" / "manifest.webmanifest", media_type="application/manifest+json")
