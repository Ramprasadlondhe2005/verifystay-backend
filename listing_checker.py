import json, os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA     = json.load(open(os.path.join(BASE_DIR, "property_data.json")))
FRAUD_KW = DATA["fraud_keywords"]

URGENCY_WORDS = [
    "book now or lose","last room","only today price",
    "price hike tomorrow","urgent booking","limited time offer",
    "book fast","going fast","act now"
]


def check_listing(title: str = "", description: str = "") -> dict:
    full       = (title + " " + description).lower()
    red_flags  = [w for w in FRAUD_KW    if w in full]
    urgency    = [w for w in URGENCY_WORDS if w in full]

    if not red_flags and not urgency:
        score  = 15
        reason = "No fraud keywords found in listing"
    elif not red_flags and urgency:
        score  = 8
        reason = f"Urgency tactics found: '{urgency[0]}'"
    elif len(red_flags) <= 1:
        score  = 3
        reason = f"Red flag found: '{red_flags[0]}'"
    else:
        score  = 0
        reason = f"{len(red_flags)} red flags found — high fraud risk"

    return {
        "score":          score,
        "max":            15,
        "red_flags":      red_flags,
        "urgency_tactics":urgency,
        "reason":         reason
    }
