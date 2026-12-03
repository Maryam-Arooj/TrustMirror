"""URL cleaning: same site gives same key (RESULT_RULES acceptance test 'URL normalised')."""
import re
from urllib.parse import urlsplit

_LABEL = re.compile(r"^(?!-)[a-z0-9-]{1,63}(?<!-)$")


def normalise(raw: str):
    """Return (host, clean_url) or (None, None) when the text is not a usable web address."""
    if not raw or not isinstance(raw, str):
        return None, None
    text = raw.strip()
    if "://" not in text:
        text = "https://" + text
    try:
        parts = urlsplit(text)
    except ValueError:
        return None, None
    if parts.scheme not in ("http", "https"):
        return None, None
    host = (parts.hostname or "").rstrip(".").lower()
    if host.startswith("www."):
        host = host[4:]
    labels = host.split(".")
    if len(labels) < 2 or not all(_LABEL.match(l) for l in labels) or labels[-1].isdigit():
        return None, None   # also rejects raw IPs (SSRF safety)
    if host in ("localhost",) or host.endswith(".local"):
        return None, None
    path = parts.path.rstrip("/")
    return host, f"https://{host}{path}"


def registered_domain(host: str) -> str:
    """Cheap registered-domain guess (tldextract replaces this in P02)."""
    labels = host.split(".")
    two_level = {"com.pk", "net.pk", "org.pk", "edu.pk", "gov.pk", "co.uk"}
    if len(labels) >= 3 and ".".join(labels[-2:]) in two_level:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])
