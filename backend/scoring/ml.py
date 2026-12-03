"""ML comparison models: Logistic Regression + Random Forest (stub until P06).

Safeguards (D-27): fixed label encoding, random_state=42, formula score is what users see.
"""
LABEL_RISKY = 1
LABEL_GENUINE = 0
RANDOM_STATE = 42
FEATURE_ORDER = ["domain_age", "owner", "brand", "contact", "payment",
                 "price", "return_policy", "reviews", "social"]


def train(rows):
    """Train LR + RF on labelled rows. Stub until P06."""
    raise NotImplementedError("ML training starts in P06")


def predict(signals):
    """Predict risky/genuine for one site. Stub until P06."""
    return None
