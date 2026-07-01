import io, re
from PIL import Image

try:
    import pytesseract
    OCR_OK = True
except ImportError:
    OCR_OK = False

LAND_KEYWORDS = [
    "7/12","satbara","७/१२","utara","survey number",
    "property card","khata","khasra","khatauni","patta",
    "land record","revenue record","mahabhulekh"
]


def extract_text(file_bytes: bytes, filename: str) -> str:
    fname = filename.lower()
    # PDF
    if fname.endswith(".pdf"):
        try:
            import fitz
            doc  = fitz.open(stream=file_bytes, filetype="pdf")
            return "\n".join(p.get_text() for p in doc)
        except Exception:
            return ""
    # Image OCR
    if not OCR_OK:
        return ""
    try:
        img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        w, h = img.size
        if w < 1000:
            img = img.resize((w*2, h*2), Image.LANCZOS)
        return pytesseract.image_to_string(img, lang="eng")
    except Exception:
        return ""


def name_match(host: str, text: str) -> dict:
    h_lower = host.lower().strip()
    t_lower = text.lower()
    if h_lower in t_lower:
        return {"found": True,  "confidence": 100,
                "reason": f"'{host}' found exactly in document"}
    parts  = [p for p in h_lower.split() if len(p) > 2]
    found  = [p for p in parts if p in t_lower]
    if len(found) >= 2:
        return {"found": True,  "confidence": 80,
                "reason": f"Name parts found: {', '.join(found)}"}
    if len(found) == 1:
        return {"found": False, "confidence": 30,
                "reason": f"Only '{found[0]}' found — not conclusive"}
    return {"found": False, "confidence": 0,
            "reason": f"'{host}' NOT found in document"}


def check_land_record(file_bytes: bytes, filename: str, host_name: str) -> dict:
    text      = extract_text(file_bytes, filename)
    t_lower   = text.lower()
    is_712    = any(k in t_lower for k in LAND_KEYWORDS)
    nm        = name_match(host_name, text)

    if is_712 and nm["found"] and nm["confidence"] >= 80:
        score = 25
    elif is_712 and nm["found"]:
        score = 18
    elif nm["found"] and nm["confidence"] >= 80:
        score = 15
    elif is_712:
        score = 8
    elif text.strip():
        score = 5
    else:
        score = 0

    return {
        "score":              score,
        "max":                25,
        "document_detected":  is_712,
        "text_extracted":     bool(text.strip()),
        "name_check":         nm,
        "reason":             nm["reason"]
    }
