def get_verdict(host_score, gps_score, land_score, listing_score) -> dict:
    # Max: host=30, gps=30, land=25, listing=15 → total=100
    total = host_score + gps_score + land_score + listing_score

    if total >= 70:
        verdict = "VERIFIED";      action = "allow"; badge = "✓"; color = "green"
    elif total >= 40:
        verdict = "NEEDS REVIEW";  action = "warn";  badge = "?"; color = "amber"
    else:
        verdict = "SUSPICIOUS";    action = "block"; badge = "✗"; color = "red"

    reasons = []
    if host_score == 0:
        reasons.append("Host identity not verified — no valid PAN or Aadhaar")
    elif host_score < 15:
        reasons.append("Host identity partially verified — name mismatch or missing documents")
    if gps_score == 0:
        reasons.append("GPS verification failed — host not at property location")
    elif gps_score < 15:
        reasons.append("GPS partially verified — host near but not at property")
    if land_score == 0:
        reasons.append("Land record not verified — 7/12 missing or name not found")
    elif land_score < 15:
        reasons.append("Land record partially verified — document detected but name unclear")
    if listing_score == 0:
        reasons.append("Listing has multiple fraud keywords — advance payment or bypass tactics")
    elif listing_score < 8:
        reasons.append("Listing has suspicious keywords — review before publishing")

    return {
        "total_score": total,
        "max_score":   100,
        "verdict":     verdict,
        "action":      action,
        "badge":       badge,
        "color":       color,
        "reasons":     reasons,
        "breakdown": {
            "host":    {"score": host_score,    "max": 30,
                        "label": "Host Identity (PAN + Aadhaar)"},
            "gps":     {"score": gps_score,     "max": 30,
                        "label": "GPS Location Verify"},
            "land":    {"score": land_score,    "max": 25,
                        "label": "7/12 Land Record"},
            "listing": {"score": listing_score, "max": 15,
                        "label": "Listing Keyword Scan"}
        }
    }
