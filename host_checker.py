import re, json, os

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DATA      = json.load(open(os.path.join(BASE_DIR, "property_data.json")))
HOST_DB   = {h["pan"].upper(): h for h in DATA["verified_hosts"]}
FAKE_PANS = [p.upper() for p in DATA["known_fake_pans"]]

PAN_RE     = re.compile(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$')
AADHAAR_RE = re.compile(r'^\d{12}$')


def name_similarity(a: str, b: str) -> float:
    a, b   = a.lower().split(), b.lower().split()
    common = sum(1 for w in a if w in b)
    return common / max(len(a), len(b))


def check_host(host_name: str, pan: str = "", aadhaar: str = "") -> dict:
    score    = 0
    findings = []

    pan_clean = pan.strip().upper()
    aadh_clean = re.sub(r'[\s\-]', '', aadhaar.strip())

    # --- PAN ---
    if pan_clean:
        if pan_clean in FAKE_PANS:
            findings.append("PAN is in known fraud list")
        elif not PAN_RE.match(pan_clean):
            findings.append("Invalid PAN format")
        elif pan_clean in HOST_DB:
            record     = HOST_DB[pan_clean]
            sim        = name_similarity(host_name, record["name"])
            if sim >= 0.8:
                score += 20
                findings.append(f"PAN verified — matches '{record['name']}' in records")
            elif sim >= 0.5:
                score += 10
                findings.append(f"PAN found but name partially matches '{record['name']}'")
            else:
                score += 3
                findings.append(f"PAN found but name mismatch — expected '{record['name']}'")
        else:
            score += 10
            findings.append("PAN format valid — not in local DB (real system: NSDL API)")
    else:
        findings.append("No PAN provided")

    # --- Aadhaar ---
    if aadh_clean:
        if AADHAAR_RE.match(aadh_clean):
            score += 10
            findings.append("Aadhaar format valid (12-digit)")
        else:
            findings.append("Invalid Aadhaar format")
    else:
        findings.append("No Aadhaar provided")

    return {
        "score":    min(score, 30),
        "max":      30,
        "pan_valid": bool(pan_clean and PAN_RE.match(pan_clean)),
        "aadhaar_valid": bool(aadh_clean and AADHAAR_RE.match(aadh_clean)),
        "findings": findings,
        "reason":   findings[0] if findings else "No identity provided"
    }
