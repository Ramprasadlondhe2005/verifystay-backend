# VerifyStay — Backend

> A 4-layer verification API for Airbnb property listings — built with Python + FastAPI

[![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?style=flat-square)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

---

## What is VerifyStay?

VerifyStay is a verification layer that runs **before** any Airbnb listing goes live.

It checks 4 things in under 8 seconds:

| Check | Max Score | What It Verifies |
|-------|-----------|-----------------|
| 🪪 Host Identity (PAN + Aadhaar) | 30 pts | Is the host a real, government-verified person? |
| 📍 GPS Location | 30 pts | Is the host physically at the property? |
| 📄 7/12 Land Record OCR | 25 pts | Does the host own the listed property? |
| 🔍 Listing Keywords | 15 pts | Does the listing demand advance payment? |
| **Total** | **100 pts** | **Combined Trust Score** |

**Score 70+** → ✅ VERIFIED — listing goes live  
**Score 40–69** → ⚠️ NEEDS REVIEW — manual check  
**Score 0–39** → ❌ SUSPICIOUS — listing blocked  

---

## Project Structure

```
verifystay-backend/
├── main.py              # FastAPI app — POST /verify endpoint
├── host_checker.py      # PAN + Aadhaar verification
├── gps_checker.py       # Haversine GPS distance check
├── photo_checker.py     # EXIF GPS extraction from photo
├── land_checker.py      # 7/12 OCR + host name match
├── listing_checker.py   # Fraud keyword scan
├── verdict_engine.py    # Scoring + verdict logic
├── property_data.json   # Demo host + fraud keyword database
├── requirements.txt     # Python dependencies
└── railway.toml         # Render/Railway deploy config
```

---

## API Reference

### `POST /verify`

Verifies a listing before it goes live.

**Request** — `multipart/form-data`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `host_name` | string | ✅ | Full name of the host |
| `pan_number` | string | ✅ | PAN card number (e.g. ABCPS1234D) |
| `aadhaar` | string | ❌ | 12-digit Aadhaar number |
| `browser_lat` | float | ✅ | Host's live GPS latitude (from browser) |
| `browser_lng` | float | ✅ | Host's live GPS longitude (from browser) |
| `listing_lat` | float | ✅ | Listing address latitude (geocoded) |
| `listing_lng` | float | ✅ | Listing address longitude (geocoded) |
| `listing_title` | string | ❌ | Title of the listing |
| `listing_desc` | string | ❌ | Description / about the property |
| `live_photo` | file | ❌ | Photo taken at property (EXIF GPS extracted) |
| `land_record` | file | ❌ | 7/12 Utara / Khasra PDF or image |

**Response** — `application/json`

```json
{
  "host_name": "Ramprasad Londhe",
  "checks": {
    "host":    { "score": 30, "pan_valid": true, "findings": ["PAN verified — matches 'Ramprasad Londhe'"] },
    "gps":     { "score": 25, "browser_distance_m": 72.3, "findings": ["Host is AT the property (72m away)"] },
    "photo":   { "has_gps": true, "lat": 17.6868, "lng": 75.9012 },
    "land":    { "score": 20, "document_detected": true, "name_check": { "found": true, "confidence": 80 } },
    "listing": { "score": 15, "red_flags": [] }
  },
  "result": {
    "total_score": 90,
    "verdict": "VERIFIED",
    "action": "allow",
    "reasons": [],
    "breakdown": {
      "host":    { "score": 30, "max": 30 },
      "gps":     { "score": 25, "max": 30 },
      "land":    { "score": 20, "max": 25 },
      "listing": { "score": 15, "max": 15 }
    }
  }
}
```

### `GET /health`

```json
{ "status": "ok" }
```

---

## Run Locally

### 1. Clone the repo

```bash
git clone https://github.com/Ramprasadlondhe2005/verifystay-backend.git
cd verifystay-backend
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** For `pytesseract` (OCR), you also need Tesseract installed:
> - **Ubuntu/Debian:** `sudo apt install tesseract-ocr`
> - **macOS:** `brew install tesseract`
> - **Windows:** [Download installer](https://github.com/UB-Mannheim/tesseract/wiki)
>
> If Tesseract is not installed, the backend still works — OCR check is skipped gracefully.

### 3. Start the server

```bash
uvicorn main:app --reload
```

API runs at: `http://localhost:8000`

Interactive docs at: `http://localhost:8000/docs`

---

## Deploy to Render (Free)

1. Push this repo to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repo
4. Set the start command:
   ```
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```
5. Click Deploy

Your API will be live at `https://verifystay-backend.onrender.com`

---

## Deploy to Railway (Free)

`railway.toml` is already included. Just:

1. Push to GitHub
2. Connect repo on [railway.app](https://railway.app)
3. Deploy — done!

---

## How GPS Verification Works

The Haversine formula calculates straight-line distance between two GPS coordinates:

```python
def haversine(lat1, lng1, lat2, lng2) -> float:
    R     = 6371000  # Earth radius in meters
    phi1  = math.radians(lat1)
    phi2  = math.radians(lat2)
    dphi  = math.radians(lat2 - lat1)
    dlam  = math.radians(lng2 - lng1)
    a     = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlam/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
```

**Thresholds:**
- ≤ 100m → 15 points (host AT property)
- ≤ 500m → 8 points (host NEAR property)
- > 500m → 0 points (mismatch)

Same logic applies to Photo EXIF GPS vs Listing GPS.

---

## How 7/12 OCR Works

```
Host uploads 7/12 PDF or image
         ↓
pytesseract extracts all text
         ↓
Check for land record keywords (satbara, utara, survey number...)
         ↓
Search for host name in extracted text (exact + partial match)
         ↓
Score 0–25 based on document type + name confidence
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| API Framework | Python + FastAPI |
| EXIF GPS | piexif + Pillow |
| OCR | pytesseract |
| Data Validation | Pydantic |
| Deployment | Render / Railway |

---

## Demo Test Cases

**FAKE listing → BLOCKED (0/100)**
```
host_name: Rajesh Kumar
pan_number: AAAAA1111A
browser_lat/lng: (Solapur coords)
listing_lat/lng: (Goa coords)
listing_desc: "Pay Rs 2000 UPI advance to confirm booking"
→ Result: 0/100 SUSPICIOUS ❌
```

**REAL listing → VERIFIED (90/100)**
```
host_name: Ramprasad Londhe
pan_number: ABCPS1234D
browser_lat/lng: (actual location)
listing_lat/lng: (same location geocoded)
land_record: satbara.pdf
listing_desc: "Peaceful farmhouse near Tulshi. Free parking."
→ Result: 90/100 VERIFIED ✅
```

---

## Author

**Ramprasad Vilas Londhe**  
B.Tech IT  
[github.com/Ramprasadlondhe2005](https://github.com/Ramprasadlondhe2005)  
[ramprasadlondhe24@gmail.com](mailto:ramprasadlondhe24@gmail.com)

---

*Built to pitch Airbnb's Trust & Safety team — solving a real problem with a real solution.*
