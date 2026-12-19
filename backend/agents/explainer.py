"""Explainer Agent: short EN / Roman Urdu reasons from signals (templates; Gemini later).

Wording rule: never say "fake", "scam" or "fraud" (RESULT_RULES section 4).
"""
TEMPLATES = {
    "domain_age": ("The website domain is new.", "Is website ka domain naya hai."),
    "owner": ("The owner's name is hidden.", "Malik ka naam chhupaya gaya hai."),
    "brand": ("It uses the name of {brand} but is not the official site.",
              "Yeh {brand} ka naam istemal karti hai lekin official site nahi hai."),
    "contact": ("Contact details are limited (no proper phone or address).",
                "Rabta ki maloomat kam hain (sahi phone ya pata nahi)."),
    "payment": ("Only advance payment, no cash on delivery.",
                "Sirf advance payment, cash on delivery nahi."),
    "price": ("Prices or discounts are unusually low.", "Qeematein ya discount ghair mamooli kam hain."),
    "return_policy": ("No return policy found.", "Return policy nahi mili."),
    "reviews": ("Reviews look copied or generic.", "Reviews copy ya aam si lagti hain."),
    "social": ("Social media links are empty or not the shop's own.",
               "Social media links khali hain ya shop ke apne nahi."),
}


def explain(result: dict, brand: str | None = None) -> dict:
    """Return reasons (structured) plus reasons_en / reasons_ur for every check with points > 0."""
    rows = [r for r in result.get("breakdown", []) if r.get("points")]
    rows.sort(key=lambda r: r["points"], reverse=True)
    reasons = []
    for r in rows:
        t_en, t_ur = TEMPLATES[r["check"]]
        name = brand or "a brand"
        reasons.append({"check": r["check"], "en": t_en.format(brand=name), "ur": t_ur.format(brand=name),
                        "evidence": r.get("value_found", ""), "points": r["points"], "weight": r["weight"]})
    return {
        "reasons": reasons,
        "reasons_en": [x["en"] + (f" ({x['evidence']})" if x["evidence"] else "") for x in reasons],
        "reasons_ur": [x["ur"] + (f" ({x['evidence']})" if x["evidence"] else "") for x in reasons],
    }
