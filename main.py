import json
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

from host_checker    import check_host
from gps_checker     import check_gps
from photo_checker   import check_photo
from land_checker    import check_land_record
from listing_checker import check_listing
from verdict_engine  import get_verdict

app = FastAPI(title="VerifyStay API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "VerifyStay API v2.0 — running!"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/verify")
async def verify_listing(
    # Host identity
    host_name:    str = Form(...),
    pan_number:   str = Form(""),
    aadhaar:      str = Form(""),

    # GPS from browser
    browser_lat:  float = Form(...),
    browser_lng:  float = Form(...),

    # Listing address GPS (geocoded on frontend via Google Maps)
    listing_lat:  float = Form(...),
    listing_lng:  float = Form(...),

    # Listing content
    listing_title: str = Form(""),
    listing_desc:  str = Form(""),

    # Files
    live_photo:   Optional[UploadFile] = File(None),
    land_record:  Optional[UploadFile] = File(None),
):
    # 1. Host identity check
    host_result = check_host(host_name, pan_number, aadhaar)

    # 2. Photo EXIF check
    photo_lat, photo_lng = None, None
    photo_result = {"has_gps": False, "reason": "No photo uploaded"}
    if live_photo:
        photo_bytes  = await live_photo.read()
        photo_result = check_photo(photo_bytes)
        if photo_result["has_gps"]:
            photo_lat = photo_result["lat"]
            photo_lng = photo_result["lng"]

    # 3. GPS check
    gps_result = check_gps(
        listing_lat, listing_lng,
        browser_lat, browser_lng,
        photo_lat,   photo_lng
    )

    # 4. Land record check
    land_result = {"score": 0, "max": 25, "reason": "No land record uploaded"}
    if land_record:
        land_bytes  = await land_record.read()
        land_result = check_land_record(land_bytes, land_record.filename, host_name)

    # 5. Listing keyword check
    listing_result = check_listing(listing_title, listing_desc)

    # 6. Final verdict
    verdict = get_verdict(
        host_result["score"],
        gps_result["score"],
        land_result["score"],
        listing_result["score"]
    )

    return {
        "host_name": host_name,
        "checks": {
            "host":    host_result,
            "gps":     gps_result,
            "photo":   photo_result,
            "land":    land_result,
            "listing": listing_result
        },
        "result": verdict
    }
