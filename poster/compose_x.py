"""Double-exposure key art: a character, another character inside them, the world around them.

python3 compose_x.py <inner> <out.jpg> [--bleed] [--mask-preview m.png]
  inner = cast    the seven as silhouettes in fire glow (make_cast_inner.py)
          burner  the void-deck fire where paper is burned for the original Julian (Ch20)
          julian  Julian, the Echo who wants to live, low angle (Ch18)
The big character is the white Echo from Ch05, cut out by a luminance key; the world is the
continuity-station corridor of Echoes (Ch18).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

R = Path(__file__).resolve().parent / "renders"

# MetaHuman heroes: crop of the 2160x3840 portrait render, placement (x, y, width) on the canvas, exposure gain
HEROES = {
    "Julian": dict(crop=(0.0, 0.12, 0.95, 0.95), place=(0.34, 0.035, 0.98), gain=1.15),
    "Rhea":   dict(crop=(0.12, 0.24, 1.0, 1.0), place=(0.30, 0.04, 1.02), gain=1.2),
}

INNER = {
    # the supporting cast, lit and clearly seen (place_group), with the fire low behind them
    "group": dict(group=True, fire=(0.74, 0.985), embers=260),
    # the seven (six MetaHumans + Maya as her Echo) as silhouettes in fire glow, built by make_cast_inner.py
    "cast": dict(src="lineup/cast_inner.png", crop=(0.0, 0.0, 1.0, 1.0), flip=False, bp=0.0, gain=1.15, tint=(1.0, 1.0, 1.0),
                 at=(0.65, 0.61, 0.5, 0.52), fire=(0.65, 0.665), w=0.72, feather=(0.04, 0.38, 0.02, 0.03),
                 spill=(0.63, 0.60, 0.46, 0.17)),
    # crop (fractions of the frame), and where its subject should land inside the Echo's body
    "burner": dict(src="ch4k/Ch20_10_line.png", crop=(0.33, 0.12, 0.75, 0.78), flip=False, bp=0.08, gain=1.5, tint=(1.0, 0.55, 0.28),
                   at=(0.71, 0.46, 0.45, 0.12), fire=(0.71, 0.60), w=0.62),
    "julian": dict(src="ch4k/Ch18_17_line.png", crop=(0.10, 0.0, 0.62, 0.83), flip=True, bp=0.05, gain=1.2, tint=(1.0, 0.50, 0.25),
                   at=(0.72, 0.41, 0.36, 0.04), fire=(0.72, 0.64), w=0.36),
}

def ramp(n, a, b):
    t = np.clip((np.arange(n) - a) / max(b - a, 1), 0, 1)
    return t * t * (3 - 2 * t)

def load(src, crop, flip=False):
    s = Image.open(R / src).convert("RGB")
    x0, y0, x1, y1 = crop
    s = s.crop((round(x0 * s.width), round(y0 * s.height), round(x1 * s.width), round(y1 * s.height)))
    return s.transpose(Image.FLIP_LEFT_RIGHT) if flip else s

def echo_mask(img):
    """Soft silhouette of the white Echo: threshold, close the seams, fill the visor, feather."""
    lum = np.asarray(img.convert("L"), np.float32) / 255
    h, w = lum.shape
    m = (lum > 0.46).astype(np.uint8) * 255
    m[: round(0.20 * h)] = 0                                                   # ceiling lights above the head
    m[round(0.95 * h):] = 0                                                    # subtitle line
    m[:, : round(0.15 * w)] = 0                                                # bright wall edge, far left
    small = Image.fromarray(m).resize((480, round(480 * h / w)), Image.BILINEAR).point(lambda v: 255 if v > 90 else 0)
    small = small.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.MinFilter(17))     # close panel seams
    # fill holes (visor, chest ring): flood the background from the border; whatever stays black is a hole
    flood = small.copy()
    for x in range(0, flood.width, 8):
        for y in (0, flood.height - 1):
            if flood.getpixel((x, y)) == 0:
                ImageDraw.floodfill(flood, (x, y), 128)
    for y in range(0, flood.height, 8):
        for x in (0, flood.width - 1):
            if flood.getpixel((x, y)) == 0:
                ImageDraw.floodfill(flood, (x, y), 128)
    filled = flood.point(lambda v: 0 if v == 128 else 255)
    # neck notch: fill each column between its top and bottom pixel (skips stray specks)
    f = np.asarray(filled).copy()
    for x in range(f.shape[1]):
        ys = np.where(f[:, x] > 0)[0]
        if len(ys) > 40: f[ys[0]:ys[-1] + 1, x] = 255
    filled = Image.fromarray(f)
    filled = filled.filter(ImageFilter.MinFilter(3))                                      # pull the edge in a touch
    big = filled.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(w / 900))
    return np.asarray(big, np.float32) / 255

def embers(H, W, cx, cy, spread, n, rng):
    """Orange sparks rising from (cx, cy): small blurred dots, denser and brighter low down."""
    layer = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        up = rng.random() ** 1.6
        x = cx + rng.normal(0, spread * (0.35 + up))
        y = cy - up * spread * 3.2
        r = max(1.0, rng.normal(W / 900, W / 2200))
        d.ellipse((x - r, y - r, x + r, y + r), fill=int(255 * (1 - up) ** 0.6 * rng.uniform(0.4, 1)))
    soft = np.asarray(layer.filter(ImageFilter.GaussianBlur(W / 1400)), np.float32) / 255
    glow = np.asarray(layer.filter(ImageFilter.GaussianBlur(W / 260)), np.float32) / 255
    return np.clip(soft * 1.6 + glow * 1.2, 0, 1)

# The supporting cast, lit (unreal/build_group.py), each cut out by the group's silhouette pass and placed
# like an ensemble poster: (name, centre x, top y, height) as canvas fractions; height covers head to mid-thigh.
# Listed back to front. Figures in the render, left to right: Kessler, Claire, Julian, Leo, Vance, Maya.
GROUP_ORDER = ["Kessler", "Claire", "Julian", "Leo", "Vance", "Maya"]
GROUP_PLACE = [("Kessler", 0.445, 0.705, 0.86), ("Claire", 0.560, 0.695, 0.88), ("Maya", 0.955, 0.700, 0.86),
               ("Vance", 0.895, 0.775, 0.92), ("Leo", 0.800, 0.845, 0.97), ("Julian", 0.660, 0.880, 1.00)]
# (name, centre x, hip-line y, depth factor): one shared scale, so the cast's real height differences survive;
# the depth factor shrinks the back rows a little further for depth. Julian's head-to-hip fills FRONT_H.
FRONT_H = 0.285

def place_group(canvas, W, H, yy, xx):
    beauty = np.asarray(Image.open(R / "group/group_beauty.png").convert("RGB"), np.float32) / 255
    mat = np.asarray(Image.open(R / "group/group_matte.png").convert("L"), np.float32) / 255
    alpha = np.clip((0.90 - mat) / 0.30, 0, 1)
    solid = alpha > 0.5
    xs = np.where(solid.any(0))[0]
    runs, start, prev = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - prev > 8:
            runs.append((start, prev)); start = x
        prev = x
    runs.append((start, prev))
    boxes = {}
    for name, (x0, x1) in zip(GROUP_ORDER, runs):
        rows = np.where(solid[:, x0:x1 + 1].any(1))[0]
        boxes[name] = (x0 - 12, rows[0] - 12, x1 + 12, rows[0] + int(0.60 * (rows[-1] - rows[0])))
    # fire glow behind them, low and right, and the smoke it lights
    d2 = ((xx - 0.72 * W) / (0.42 * W)) ** 2 + ((yy - 0.97 * H) / (0.34 * H)) ** 2
    q = np.clip(1 - d2, 0, 1) ** 1.3
    canvas *= (1 - 0.75 * q)[..., None]
    canvas[:] = 1 - (1 - canvas) * (1 - (0.85 * q)[..., None] * np.array([1.0, 0.50, 0.20], np.float32))
    scale = FRONT_H * H / (boxes["Julian"][3] - boxes["Julian"][1])
    for name, cx, hip, depth in GROUP_PLACE:
        x0, y0, x1, y1 = boxes[name]
        fig = beauty[y0:y1, x0:x1]; a = alpha[y0:y1, x0:x1]
        th = round(fig.shape[0] * scale * depth); tw = round(fig.shape[1] * th / fig.shape[0])
        top = hip - th / H
        fig = np.asarray(Image.fromarray((fig * 255).astype(np.uint8)).resize((tw, th), Image.LANCZOS), np.float32) / 255
        a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((tw, th), Image.LANCZOS), np.float32) / 255
        a = a * (1 - ramp(th, 0.62 * th, th))[:, None]                     # legs dissolve into the smoke
        depth = (depth - 0.86) / 0.14                                        # 0 = back row, 1 = front
        fig = fig * (0.85 + 0.25 * depth) + (1 - depth) * 0.03 * np.array([0.5, 0.6, 0.7], np.float32)
        X, Y = round(cx * W - tw / 2), round(top * H)
        a0, b0, a1, b1 = max(X, 0), max(Y, 0), min(X + tw, W), min(Y + th, H)
        f = fig[b0 - Y:b1 - Y, a0 - X:a1 - X]; al = a[b0 - Y:b1 - Y, a0 - X:a1 - X][..., None]
        canvas[b0:b1, a0:a1] = canvas[b0:b1, a0:a1] * (1 - al) + f * al

def main():
    inner = INNER[sys.argv[1]]
    out = sys.argv[2]
    W, H = (3508, 4961) if "--bleed" in sys.argv else (3350, 4775)
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # --- the world: the continuity-station corridor, full height, fogged and out of focus;
    #     its far end opens on the left, its crowd of Echoes stands behind the big Echo
    world = load("ch4k/Ch18_12_use.png", (0.0, 0.0, 1.0, 1.0))
    s = H / world.height
    world = world.resize((round(world.width * s), H), Image.LANCZOS)
    ox = round(0.13 * world.width)
    world = world.crop((ox, 0, ox + W, H)).filter(ImageFilter.GaussianBlur(W / 170))
    canvas = np.asarray(world, np.float32) / 255
    lum = canvas.mean(axis=2, keepdims=True)
    canvas = (lum * 0.6 + canvas * 0.4) * np.array([0.78, 0.92, 1.05], np.float32) * 0.55   # desaturate, teal, dim
    haze = (0.12 * np.exp(-((yy - 0.42 * H) / (0.24 * H)) ** 2))[..., None] * np.array([0.55, 0.70, 0.80], np.float32)
    canvas = canvas + haze                                                                       # fog at the horizon

    # --- the hero: big, on the right, facing left; the world shows around it.
    #     --hero Julian|Rhea uses a lit MetaHuman portrait (unreal/build_portrait.py) cut out by its silhouette pass;
    #     without it, the old mannequin Echo from Ch05.
    hero = sys.argv[sys.argv.index("--hero") + 1] if "--hero" in sys.argv else None
    if hero:
        h = HEROES[hero]
        echo = load(f"portrait/{hero}_beauty.png", h["crop"])
        mat = np.asarray(load(f"portrait/{hero}_matte.png", h["crop"]).convert("L"), np.float32) / 255
        m = np.clip((0.90 - mat) / 0.30, 0, 1)                      # dark silhouette against the glowing wall
        hx, hy, hw = h["place"]
    else:
        echo = load("ch4k/Ch05_15_line.png", (0.04, 0.0, 0.54, 0.86), flip=True)
        m = echo_mask(echo)
        hx, hy, hw = 0.10, 0.0, 1.30
    ew = round(hw * W); eh = round(echo.height * ew / echo.width)
    echo = np.asarray(echo.resize((ew, eh), Image.LANCZOS), np.float32) / 255
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((ew, eh), Image.LANCZOS), np.float32) / 255
    X, Y = round(hx * W), round(hy * H)
    if hero:
        echo = np.clip(echo * HEROES[hero]["gain"], 0, 1)
    E = np.zeros((H, W, 3), np.float32); M = np.zeros((H, W), np.float32)
    x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X + ew, W), min(Y + eh, H)
    E[y0:y1, x0:x1] = echo[y0 - Y:y1 - Y, x0 - X:x1 - X]
    M[y0:y1, x0:x1] = m[y0 - Y:y1 - Y, x0 - X:x1 - X]
    M *= (1 - ramp(H, 0.55 * H, 0.82 * H))[:, None]                                         # body dissolves downward

    if inner.get("group"):
        canvas = canvas * (1 - M[..., None]) + E * M[..., None]
        place_group(canvas, W, H, yy, xx)
    else:
        canvas = inner_scene(canvas, inner, E, M, W, H, yy, xx)

    # --- embers rising from the fire through the body and out
    em = embers(H, W, cx=inner["fire"][0] * W, cy=inner["fire"][1] * H, spread=0.07 * W, n=inner.get("embers", 560), rng=rng)
    canvas = 1 - (1 - canvas) * (1 - em[..., None] * np.array([1.0, 0.45, 0.12], np.float32))
    return finish(canvas, W, H, yy, xx, rng, out)

def inner_scene(canvas, inner, E, M, W, H, yy, xx):
    """A scene inside the hero's body (cast silhouettes, the burner, Julian), or spilling out of it."""
    spill = inner.get("spill")         # (cx, cy, rx, ry): the scene spills out of the body in a soft oval
    inner_w = (0 * M) if spill else M * ramp(H, 0.40 * H, 0.56 * H)[:, None]
    E *= (1 - 0.85 * inner_w)[..., None]
    sc = load(inner["src"], inner["crop"], inner["flip"])
    iw = round(inner["w"] * W); ih = round(sc.height * iw / sc.width)
    sc = sc.resize((iw, ih), Image.LANCZOS)
    sc = np.asarray(sc, np.float32) / 255
    sc = np.clip((sc - inner["bp"]) / (1 - inner["bp"]), 0, 1) * inner["gain"]
    sc = sc * (0.35 + 0.65 * np.array(inner["tint"], np.float32))                          # push it toward fire
    ft, fb, fl, fr = inner.get("feather", (0.12, 0.30, 0.25, 0.25))
    sc *= ((ramp(ih, 0, ft * ih) * (1 - ramp(ih, (1 - fb) * ih, ih)))[:, None] * (ramp(iw, 0, fl * iw) * (1 - ramp(iw, (1 - fr) * iw, iw)))[None, :])[..., None]
    IX, IY = round(inner["at"][0] * W - inner["at"][2] * iw), round(inner["at"][1] * H - inner["at"][3] * ih)
    S = np.zeros((H, W, 3), np.float32)
    a0, b0, a1, b1 = max(IX, 0), max(IY, 0), min(IX + iw, W), min(IY + ih, H)
    S[b0:b1, a0:a1] = sc[b0 - IY:b1 - IY, a0 - IX:a1 - IX]
    soft_inner = np.asarray(Image.fromarray((np.clip(inner_w, 0, 1) * 255).astype(np.uint8))
                            .filter(ImageFilter.GaussianBlur(W / 120)), np.float32) / 255
    E = 1 - (1 - E) * (1 - S * soft_inner[..., None])

    canvas = canvas * (1 - M[..., None]) + E * M[..., None]
    if spill:
        cx, cy, rx, ry = spill
        d2 = ((xx - cx * W) / (rx * W)) ** 2 + ((yy - cy * H) / (ry * H)) ** 2
        q = np.clip(1 - d2, 0, 1) ** 1.2
        canvas *= (1 - 0.9 * q)[..., None]                                   # body and world go dark there
        canvas = 1 - (1 - canvas) * (1 - S * q[..., None])                  # and the glow shows through
    return canvas

def finish(canvas, W, H, yy, xx, rng, out):
    # --- scrims for the template's text, then grade
    d = np.sqrt(((xx - 0.18 * W) / (0.50 * W)) ** 2 + ((yy - 0.74 * H) / (0.20 * H)) ** 2)
    canvas *= (0.30 + 0.70 * np.clip(d, 0, 1) ** 2)[..., None]
    canvas *= (0.45 + 0.55 * ramp(H, 0.0, 0.16 * H))[:, None, None]
    canvas = np.clip(canvas, 0, 1)
    canvas = canvas + 0.45 * (canvas - canvas ** 2) * (2 * canvas - 1)
    r = np.sqrt(((xx - 0.55 * W) / (0.85 * W)) ** 2 + ((yy - 0.40 * H) / (0.80 * H)) ** 2)
    canvas *= np.clip(1.08 - 0.55 * r ** 2, 0.35, 1)[..., None]
    grain = rng.normal(0, 0.018, (H, W, 1)).astype(np.float32)
    canvas = np.clip(canvas + grain * (0.4 + canvas.mean(axis=2, keepdims=True)), 0, 1)

    Image.fromarray((canvas * 255 + 0.5).astype(np.uint8)).save(out, quality=93, subsampling=0, dpi=(300, 300))
    print(out, W, H)

if __name__ == "__main__":
    main()
