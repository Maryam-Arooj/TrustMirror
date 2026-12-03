"""Safe page download: timeouts, size limit, no forms, no files (stub until P02/P04)."""
from backend import config


def fetch(url: str) -> dict:
    """Download a page safely. Stub: returns no HTML."""
    print(f"[Fetch] {url} -> stub (timeout {config.FETCH_TIMEOUT_S}s, max {config.FETCH_MAX_BYTES} bytes)")
    return {"ok": None, "status": None, "html": None, "final_url": url, "error": "stub"}
