"""Central settings: secrets from .env, weights and thresholds in one place."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv is optional for running tests
    pass

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
BRANDS_CSV = DATA_DIR / "brands.csv"
KNOWN_GENUINE_CSV = DATA_DIR / "known_genuine.csv"

# Secrets (filled in January; empty is fine in December)
DATABASE_URL = os.getenv("DATABASE_URL", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "")
APP_ENV = os.getenv("APP_ENV", "local")
# Demo mode (D-35): agents are not connected yet, results use data/demo and show a "Demo data" badge
DEMO_MODE = os.getenv("DEMO_MODE", "1") == "1"
FRONTEND_DIR = ROOT_DIR / "frontend"
SEED_LINKS_CSV = DATA_DIR / "seed_links.csv"

# Scoring v1.1 (MASTER_ROADMAP section 3). Keys are the 9 check names.
WEIGHTS = {
    "domain_age": 20,
    "owner": 10,
    "brand": 20,
    "contact": 10,
    "payment": 15,
    "price": 10,
    "return_policy": 5,
    "reviews": 5,
    "social": 5,
}
MIN_KNOWN_CHECKS = 4          # fewer known checks -> not_enough_data
LOW_MAX = 29                  # 0-29 Low
MEDIUM_MAX = 59               # 30-59 Medium, 60-100 High
DISCOUNT_RISK_PCT = 50        # max discount >= 50% -> price signal 1
REFERENCE_PRICE_RATIO = 0.5   # brand copies: median <= 50% of reference -> 1

# Safe fetching (used from January)
FETCH_TIMEOUT_S = 15
FETCH_MAX_BYTES = 3_000_000
TOTAL_TIMEOUT_S = 60

DISCLAIMER_EN = ("This is an automated risk estimate based on public signals, "
                 "not a legal judgment. Verify before paying.")
DISCLAIMER_UR = ("Yeh public signals par mabni automatic risk andaza hai, "
                 "qanooni faisla nahi. Payment se pehle tasdeeq karein.")
