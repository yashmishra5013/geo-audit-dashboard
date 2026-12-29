"""Geo helpers: distance and the GPS / capture time stored inside a photo (EXIF)."""

import math
from datetime import datetime


# ---------------------------------------------------------------- geo helpers
def haversine_m(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(a))


def _deg(v, ref):
    d = float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
    return -d if ref in ("S", "W") else d


def exif_gps(img):
    try:
        g = img.getexif().get_ifd(0x8825)
        if g and 2 in g and 4 in g:
            return _deg(g[2], g.get(1, "N")), _deg(g[4], g.get(3, "E"))
    except Exception:
        pass
    return None


def exif_time(img):
    """Capture time stored inside the photo (EXIF DateTimeOriginal), as epoch seconds, or None."""
    try:
        ex = img.getexif()
        v = ex.get_ifd(0x8769).get(0x9003) or ex.get(0x0132)
        return datetime.strptime(str(v), "%Y:%m:%d %H:%M:%S").timestamp() if v else None
    except Exception:
        return None
