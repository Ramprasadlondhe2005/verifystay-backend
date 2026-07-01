import math


def haversine(lat1, lng1, lat2, lng2) -> float:
    R     = 6371000
    phi1  = math.radians(lat1); phi2 = math.radians(lat2)
    dphi  = math.radians(lat2 - lat1)
    dlam  = math.radians(lng2 - lng1)
    a     = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlam/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))


def check_gps(listing_lat, listing_lng,
              browser_lat, browser_lng,
              photo_lat=None, photo_lng=None) -> dict:

    score    = 0
    findings = []

    # --- Check 1: Browser GPS vs Listing address ---
    b_dist = haversine(browser_lat, browser_lng, listing_lat, listing_lng)
    if b_dist <= 100:
        score += 15
        findings.append(f"Host is AT the property ({round(b_dist)}m away) ✓")
    elif b_dist <= 500:
        score += 8
        findings.append(f"Host is near the property ({round(b_dist)}m away)")
    else:
        findings.append(f"Host is {round(b_dist/1000,1)}km away from listed property — mismatch!")

    # --- Check 2: Photo EXIF GPS vs Listing ---
    if photo_lat is not None and photo_lng is not None:
        p_dist = haversine(photo_lat, photo_lng, listing_lat, listing_lng)
        if p_dist <= 100:
            score += 15
            findings.append(f"Photo GPS matches property location ({round(p_dist)}m) ✓")
        elif p_dist <= 300:
            score += 8
            findings.append(f"Photo taken near property ({round(p_dist)}m)")
        else:
            findings.append(f"Photo GPS is {round(p_dist/1000,1)}km from listing — photo not taken here!")
    else:
        findings.append("No GPS in photo EXIF — turn on camera location for verification")

    return {
        "score":              min(score, 30),
        "max":                30,
        "browser_distance_m": round(b_dist, 1),
        "photo_distance_m":   round(haversine(photo_lat or listing_lat,
                                               photo_lng or listing_lng,
                                               listing_lat, listing_lng), 1)
                              if photo_lat else None,
        "findings": findings,
        "reason":   findings[0]
    }
