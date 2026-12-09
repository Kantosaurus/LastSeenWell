"""Key-art composites: Maya's face (4K debug cam) over one later-chapter scene.

python3 compose.py <variant> <out.jpg> [--bleed]
Variants: C (Echo close-up), A (void-deck burner), D (Echo corridor), B (getai stage).
Scene crops are fractions of the source frame, so 720p stand-ins and 4K renders both work.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

SP = Path(__file__).resolve().parent / "renders"  # 4K captures from Unreal (debug4k/, ch4k/)
EV = Path("/home/ains/Documents/Unreal Projects/LastSeenWell/production/qa/evidence/fullplay/2026-11-10-fab")
FACE = SP / "debug4k/01_open.png"   # before the stroke: composed, no droop

def scene(name):  # prefer the 4K re-render, fall back to the 720p evidence frame
    p = SP / "ch4k" / name
    return p if p.exists() else EV / name

# crop = (x0, y0, x1, y1) fractions; place = (x, y, width) fractions of the canvas; flip = mirror left-right
VARIANTS = {
    "C": dict(src="Ch05_15_line.png", crop=(0.04, 0.0, 0.44, 0.80), flip=True,  place=(0.49, 0.47, 0.64), gain=0.80, bp=0.34, blur=1.5),
    "A": dict(src="Ch20_10_line.png", crop=(0.22, 0.08, 0.86, 0.80), flip=False, place=(0.24, 0.52, 0.92), gain=1.15, bp=0.10, blur=2.0),
    "D": dict(src="Ch18_14_use.png",  crop=(0.0, 0.0, 1.0, 0.92),  flip=False, place=(-0.04, 0.55, 1.12), gain=1.0, bp=0.16, blur=2.0),
    "B": dict(src="Ch20_01_choice.png", crop=(0.18, 0.16, 1.0, 0.76), flip=False, place=(0.10, 0.56, 1.02), gain=1.0, bp=0.14, blur=2.0),
}

def ramp(n, a, b):
    """0 before a, 1 after b, smoothstep between (indices along an axis of length n)."""
    t = np.clip((np.arange(n) - a) / max(b - a, 1), 0, 1)
    return t * t * (3 - 2 * t)

def main():
    v = VARIANTS[sys.argv[1]]
    out = sys.argv[2]
    bleed = "--bleed" in sys.argv
    W, H = (3508, 4961) if bleed else (3350, 4775)   # A3 at 300 dpi, or the template's art box
    canvas = np.zeros((H, W, 3), np.float32)

    # --- Maya: crop off the phone overlay, fill the width, fade into darkness below the chin
    face = Image.open(FACE).convert("RGB")
    face = face.crop((0, 0, 2290, 2160))
    fh = round(face.height * W / face.width)
    face = np.asarray(face.resize((W, fh), Image.LANCZOS), np.float32) / 255
    face *= 1.45  # lift the very dark capture a touch before grading
    fade_y = 1 - ramp(fh, 0.76 * fh, 0.995 * fh)
    fade_x = ramp(W, -0.1 * W, 0.18 * W) * 0.35 + 0.65   # darker left edge for the stacked text
    face *= (fade_y[:, None] * fade_x[None, :])[..., None]
    canvas[:fh] = face[: min(fh, H)]

    # --- the later-chapter scene, screened in below her: the city she leaves behind
    s = Image.open(scene(v["src"])).convert("RGB")
    x0, y0, x1, y1 = v["crop"]
    s = s.crop((round(x0 * s.width), round(y0 * s.height), round(x1 * s.width), round(y1 * s.height)))
    if v["flip"]:
        s = s.transpose(Image.FLIP_LEFT_RIGHT)
    px, py, pw = v["place"]
    sw = round(pw * W); sh = round(s.height * sw / s.width)
    s = s.resize((sw, sh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(v["blur"] * sw / 2400))
    s = np.asarray(s, np.float32) / 255
    s = np.clip((s - v["bp"]) / (1 - v["bp"]), 0, 1) ** 1.1 * v["gain"]   # crush the greybox room to black
    m = ramp(sh, 0.0, 0.60 * sh)[:, None] * (1 - ramp(sh, 0.78 * sh, sh))[:, None]
    m = m * (ramp(sw, 0, 0.30 * sw) * (1 - ramp(sw, 0.72 * sw, sw)))[None, :]
    X, Y = round(px * W), round(py * H)
    cx0, cy0 = max(X, 0), max(Y, 0)
    cx1, cy1 = min(X + sw, W), min(Y + sh, H)
    layer = s[cy0 - Y: cy1 - Y, cx0 - X: cx1 - X]
    mm = m[cy0 - Y: cy1 - Y, cx0 - X: cx1 - X][..., None]
    base = canvas[cy0:cy1, cx0:cx1]
    screened = 1 - (1 - base) * (1 - layer)          # screen: light adds, dark leaves her alone
    canvas[cy0:cy1, cx0:cx1] = base + (screened - base) * mm

    # --- scrim under the template's title and description (lower left)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - 0.18 * W) / (0.50 * W)) ** 2 + ((yy - 0.74 * H) / (0.20 * H)) ** 2)
    canvas *= (0.28 + 0.72 * np.clip(d, 0, 1) ** 2)[..., None]

    # --- grade: cool shadows, warm skin, gentle S-curve, vignette, grain
    lum = canvas.mean(axis=2, keepdims=True)
    shadow = np.clip(1 - lum * 2.2, 0, 1)
    canvas += shadow * np.array([-0.012, 0.004, 0.014], np.float32)
    canvas = np.clip(canvas, 0, 1)
    canvas = canvas + 0.5 * (canvas - canvas ** 2) * (2 * canvas - 1)  # mild S-curve
    r = np.sqrt(((xx - 0.55 * W) / (0.85 * W)) ** 2 + ((yy - 0.38 * H) / (0.80 * H)) ** 2)
    canvas *= np.clip(1.08 - 0.55 * r ** 2, 0.35, 1)[..., None]
    rng = np.random.default_rng(7)
    grain = rng.normal(0, 0.018, (H, W, 1)).astype(np.float32)
    canvas = np.clip(canvas + grain * (0.4 + canvas.mean(axis=2, keepdims=True)), 0, 1)

    Image.fromarray((canvas * 255 + 0.5).astype(np.uint8)).save(out, quality=93, subsampling=0, dpi=(300, 300))
    print(out, W, H)

if __name__ == "__main__":
    main()
