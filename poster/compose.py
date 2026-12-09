"""Key-art composites from 4K Unreal captures, for the A3 template poster.

python3 compose.py <variant> <out.jpg> [--bleed]
  J  Julian, the Echo who wants to live, over the void-deck burner (paper burned for the original Julian)
  E  an Echo close-up over the station corridor of Echoes
  M  her last message at 21:52, an Echo's head faint behind it
Each layer crops a frame (fractions), places it (x, y, width as fractions of the canvas),
then blends it over the layers below. compose_faceplates_v1.py has the earlier Maya-face versions.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

R = Path(__file__).resolve().parent / "renders"   # 4K captures from Unreal (debug4k/, ch4k/)

def L(src, crop, place, flip=False, gain=1.0, bp=0.0, blur=0.0, feather=(0.1, 0.3, 0.1, 0.1), blend="normal"):
    """feather = fraction of the layer faded in from (top, bottom, left, right)."""
    return dict(src=src, crop=crop, place=place, flip=flip, gain=gain, bp=bp, blur=blur, feather=feather, blend=blend)

VARIANTS = {
    "J": [
        L("ch4k/Ch18_17_line.png", (0.04, 0.0, 0.62, 0.83), (-0.02, 0.0, 1.04), flip=False, gain=0.82,
          feather=(0.0, 0.32, 0.10, 0.0)),
        L("ch4k/Ch20_10_line.png", (0.30, 0.10, 0.80, 0.80), (0.38, 0.55, 0.70), gain=1.2, bp=0.10, blur=2,
          feather=(0.55, 0.25, 0.30, 0.20), blend="screen"),
    ],
    "E": [
        L("ch4k/Ch05_15_line.png", (0.04, 0.0, 0.54, 0.80), (0.0, 0.0, 1.0), flip=True, gain=0.95,
          feather=(0.0, 0.34, 0.12, 0.0)),
        L("ch4k/Ch18_12_use.png", (0.0, 0.10, 1.0, 0.95), (-0.05, 0.56, 1.10), gain=0.95, bp=0.16, blur=2,
          feather=(0.60, 0.22, 0.25, 0.10), blend="screen"),
    ],
    "M": [
        L("ch4k/Ch05_15_line.png", (0.04, 0.0, 0.54, 0.80), (-0.10, 0.04, 1.05), flip=False, gain=0.42, blur=6,
          feather=(0.0, 0.45, 0.0, 0.40)),
        L("debug4k/05_sent.png", (0.594, 0.069, 0.846, 0.972), (0.47, 0.07, 0.43), gain=1.0, bp=0.07,
          feather=(0.015, 0.015, 0.03, 0.03)),
    ],
}

def ramp(n, a, b):
    """0 before a, 1 after b, smoothstep between (indices along an axis of length n)."""
    t = np.clip((np.arange(n) - a) / max(b - a, 1), 0, 1)
    return t * t * (3 - 2 * t)

def place_layer(canvas, ly):
    H, W, _ = canvas.shape
    s = Image.open(R / ly["src"]).convert("RGB")
    x0, y0, x1, y1 = ly["crop"]
    s = s.crop((round(x0 * s.width), round(y0 * s.height), round(x1 * s.width), round(y1 * s.height)))
    if ly["flip"]:
        s = s.transpose(Image.FLIP_LEFT_RIGHT)
    px, py, pw = ly["place"]
    sw = round(pw * W); sh = round(s.height * sw / s.width)
    s = s.resize((sw, sh), Image.LANCZOS)
    if ly["blur"]:
        s = s.filter(ImageFilter.GaussianBlur(ly["blur"] * sw / 2400))
    a = np.asarray(s, np.float32) / 255
    if ly["bp"]:
        a = np.clip((a - ly["bp"]) / (1 - ly["bp"]), 0, 1) ** 1.1     # crush the greybox room to black
    a *= ly["gain"]
    ft, fb, fl, fr = ly["feather"]
    m = (ramp(sh, 0, ft * sh) * (1 - ramp(sh, (1 - fb) * sh, sh)))[:, None] * \
        (ramp(sw, 0, fl * sw) * (1 - ramp(sw, (1 - fr) * sw, sw)))[None, :]
    X, Y = round(px * W), round(py * H)
    cx0, cy0, cx1, cy1 = max(X, 0), max(Y, 0), min(X + sw, W), min(Y + sh, H)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    layer = a[cy0 - Y: cy1 - Y, cx0 - X: cx1 - X]
    mm = m[cy0 - Y: cy1 - Y, cx0 - X: cx1 - X][..., None]
    base = canvas[cy0:cy1, cx0:cx1]
    top = 1 - (1 - base) * (1 - layer) if ly["blend"] == "screen" else layer
    canvas[cy0:cy1, cx0:cx1] = base + (top - base) * mm

def main():
    layers = VARIANTS[sys.argv[1]]
    out = sys.argv[2]
    W, H = (3508, 4961) if "--bleed" in sys.argv else (3350, 4775)   # A3 at 300 dpi, or the template's art box
    canvas = np.zeros((H, W, 3), np.float32)
    for ly in layers:
        place_layer(canvas, ly)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # scrim under the template's title and description (lower left)
    d = np.sqrt(((xx - 0.18 * W) / (0.50 * W)) ** 2 + ((yy - 0.74 * H) / (0.20 * H)) ** 2)
    canvas *= (0.28 + 0.72 * np.clip(d, 0, 1) ** 2)[..., None]
    # scrim under the template's name line and logo (top)
    canvas *= (0.40 + 0.60 * ramp(H, 0.0, 0.17 * H))[:, None, None]
    # grade: cool shadows, gentle S-curve, vignette, grain
    lum = canvas.mean(axis=2, keepdims=True)
    canvas += np.clip(1 - lum * 2.2, 0, 1) * np.array([-0.012, 0.004, 0.014], np.float32)
    canvas = np.clip(canvas, 0, 1)
    canvas = canvas + 0.5 * (canvas - canvas ** 2) * (2 * canvas - 1)
    r = np.sqrt(((xx - 0.55 * W) / (0.85 * W)) ** 2 + ((yy - 0.38 * H) / (0.80 * H)) ** 2)
    canvas *= np.clip(1.08 - 0.55 * r ** 2, 0.35, 1)[..., None]
    grain = np.random.default_rng(7).normal(0, 0.018, (H, W, 1)).astype(np.float32)
    canvas = np.clip(canvas + grain * (0.4 + canvas.mean(axis=2, keepdims=True)), 0, 1)

    Image.fromarray((canvas * 255 + 0.5).astype(np.uint8)).save(out, quality=93, subsampling=0, dpi=(300, 300))
    print(out, W, H)

if __name__ == "__main__":
    main()
