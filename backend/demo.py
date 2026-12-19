"""Demo agent outputs (D-35) until the real Domain/Content agents are connected in P02-P04."""
import json

from backend import config
from backend.scoring.rules import NA, UNKNOWN

_FILE = config.DATA_DIR / "demo" / "agent_outputs.json"


def _clean(signals):
    """Turn JSON strings 'unknown'/'na' into the rules constants."""
    out = {}
    for k, v in signals.items():
        out[k] = UNKNOWN if v == "unknown" else NA if v == "na" else v
    return out


def get_demo(host: str):
    """Return demo agent output for a host, or None."""
    if not config.DEMO_MODE:
        return None
    try:
        data = json.loads(_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    item = data.get(host)
    if not item:
        return None
    item = dict(item)
    item["signals"] = _clean(item.get("signals", {}))
    return item


def demo_examples():
    """Hosts that have demo data (shown as example chips)."""
    try:
        return [k for k in json.loads(_FILE.read_text(encoding="utf-8")) if not k.startswith("_")]
    except (OSError, ValueError):
        return []
