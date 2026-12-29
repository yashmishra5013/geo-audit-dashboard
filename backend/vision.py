"""Small computer-vision helpers (Pillow only, no heavy ML): perceptual hash and before/after change detection."""

import io

from PIL import Image, ImageChops, ImageFilter, ImageStat

SIZE = (320, 240)


def dhash(img, size=8):
    """64-bit difference hash. Survives resizing, recompression and small colour changes, so a re-used photo is still found."""
    px = img.convert("L").resize((size + 1, size), Image.LANCZOS).tobytes()
    bits = 0
    for y in range(size):
        for x in range(size):
            i = y * (size + 1) + x
            bits = (bits << 1) | int(px[i] > px[i + 1])
    return bits


def hamming(a, b):
    return bin(a ^ b).count("1")


def _prep(img):
    """Grey, same size, lightly blurred, and normalised by mean and spread, so lighting, noise and JPEG artefacts do not count as construction."""
    g = img.convert("RGB").resize(SIZE, Image.LANCZOS).filter(ImageFilter.GaussianBlur(2)).convert("L")
    st = ImageStat.Stat(g)
    mean, spread = st.mean[0], max(st.stddev[0], 1)
    return g.point(lambda v: max(0, min(255, int(128 + (v - mean) / spread * 40))))


def change_map(before, after, threshold=25):
    """Return (percent of the picture that changed, PNG overlay with changed areas in red)."""
    mask = ImageChops.difference(_prep(before), _prep(after)).convert("L").point(lambda v: 255 if v > threshold else 0)
    pct = round(mask.tobytes().count(255) * 100 / (SIZE[0] * SIZE[1]), 1)
    base = after.convert("RGB").resize(SIZE, Image.LANCZOS).convert("RGBA")
    base.paste((224, 57, 45, 255), mask=mask.point(lambda v: 170 if v else 0))
    out = io.BytesIO()
    base.convert("RGB").save(out, "PNG")
    return pct, out.getvalue()
