"""Domain Agent: WHOIS/RDAP age and owner privacy (stub until P04)."""
from backend.scoring.rules import UNKNOWN


def check_domain(url: str) -> dict:
    """Return domain signals with evidence. Stub: everything unknown."""
    print(f"[Domain] {url} -> stub (no WHOIS in December)")
    return {
        "signals": {"domain_age": UNKNOWN, "owner": UNKNOWN},
        "evidence": {"domain_age": "not checked yet", "owner": "not checked yet"},
        "reachable": None,
    }
