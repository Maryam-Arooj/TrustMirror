"""Scan history kept in memory (until the Neon database arrives in P02). Newest first."""
import secrets
from collections import OrderedDict
from datetime import datetime

from backend.orchestrator import PKT, check_url

MAX_SCANS = 200
_SCANS: "OrderedDict[str, dict]" = OrderedDict()


def new_scan(url: str) -> dict:
    """Run a check, give it a scan id, store it and return it."""
    result = check_url(url)
    scan_id = "TM-" + datetime.now(PKT).strftime("%y%m%d") + "-" + secrets.token_hex(3).upper()
    result["scan_id"] = scan_id
    _SCANS[scan_id] = result
    _SCANS.move_to_end(scan_id, last=False)
    while len(_SCANS) > MAX_SCANS:
        _SCANS.popitem(last=True)
    return result


def get_scan(scan_id: str):
    """One stored scan, or None."""
    return _SCANS.get(scan_id)


def all_scans() -> list:
    """All stored scans, newest first."""
    return list(_SCANS.values())


def seed_demo(urls) -> None:
    """Fill an empty history with the demo examples so the page is not blank at a demo."""
    if not _SCANS:
        for u in reversed(list(urls)):
            new_scan(u)
