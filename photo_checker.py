import io
from PIL import Image

try:
    import piexif
    PIEXIF_OK = True
except ImportError:
    PIEXIF_OK = False


def dms_to_decimal(dms, ref):
    try:
        d = dms[0][0] / dms[0][1]
        m = dms[1][0] / dms[1][1] / 60
        s = dms[2][0] / dms[2][1] / 3600
        val = d + m + s
        if ref in ['S', 'W']:
            val = -val
        return val
    except Exception:
        return None


def extract_exif_gps(image_bytes: bytes):
    if not PIEXIF_OK:
        return None, None
    try:
        img      = Image.open(io.BytesIO(image_bytes))
        exif_raw = img.info.get("exif", b"")
        if not exif_raw:
            return None, None
        exif = piexif.load(exif_raw)
        gps  = exif.get("GPS", {})
        lat  = dms_to_decimal(gps.get(piexif.GPSIFD.GPSLatitude),
                               gps.get(piexif.GPSIFD.GPSLatitudeRef, b"N").decode())
        lng  = dms_to_decimal(gps.get(piexif.GPSIFD.GPSLongitude),
                               gps.get(piexif.GPSIFD.GPSLongitudeRef, b"E").decode())
        return lat, lng
    except Exception:
        return None, None


def check_photo(image_bytes: bytes) -> dict:
    lat, lng = extract_exif_gps(image_bytes)
    if lat and lng:
        return {"has_gps": True,  "lat": lat, "lng": lng,
                "reason": f"GPS in photo: {round(lat,5)}, {round(lng,5)}"}
    return {"has_gps": False, "lat": None, "lng": None,
            "reason": "No GPS EXIF in photo — camera location was off"}
