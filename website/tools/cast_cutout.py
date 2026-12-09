"""Cuts Rhea, Julian and Vance out of the WebCast renders (Scripts/web_cast.py) and stands them together in
src/assets/cast.webp, keeping their heights from the render. Prints where each one's name tag goes (story.tsx).

  python3 tools/cast_cutout.py <beauty.png> <matte.png>
The matte pass misses hair (grooms don't block the glow wall), so the alpha is the matte's silhouette joined with
anything lit in the beauty pass near it; the beauty's background is black.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "src/assets/cast.webp"
beauty = Image.open(sys.argv[1]).convert("RGB")
rgb = np.asarray(beauty, np.float32) / 255
mat = np.asarray(Image.open(sys.argv[2]).convert("L"), np.float32) / 255
sil = np.clip((0.90 - mat) / 0.30, 0, 1)
near = np.asarray(Image.fromarray((sil * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(61)), np.float32) / 255
lit = np.clip((rgb.max(2) - 0.015) / 0.05, 0, 1) * near
alpha = np.maximum(sil, lit)

solid = alpha > 0.5
xs = np.where(solid.any(0))[0]
runs, start, prev = [], xs[0], xs[0]
for x in xs[1:]:
    if x - prev > 40:
        runs.append((start, prev)); start = x
    prev = x
runs.append((start, prev))
assert len(runs) == 3, runs
figs = {}
for name, (x0, x1) in zip(["julian", "rhea", "vance"], runs):
    rows = np.where(solid[:, x0:x1 + 1].any(1))[0]
    y0, y1, x0, x1 = rows[0] - 16, rows[-1] + 16, x0 - 16, x1 + 16
    px = np.clip(rgb[y0:y1, x0:x1] * 1.2, 0, 1)
    figs[name] = (Image.fromarray((np.dstack([px, alpha[y0:y1, x0:x1]]) * 255).astype(np.uint8), "RGBA"), y1)

# Side by side with a little overlap, feet on one line; Rhea in the middle and in front. Drawn back to front.
OVERLAP = 70
ground = max(y1 for _, y1 in figs.values())
W = sum(im.width for im, _ in figs.values()) - 2 * OVERLAP
H = max(im.height + ground - y1 for im, y1 in figs.values())
canvas = Image.new("RGBA", (W, H))
x, at = 0, {}
for name in ["julian", "rhea", "vance"]:
    im, y1 = figs[name]
    at[name] = (x, H - im.height - (ground - y1), im)
    x += im.width - OVERLAP
for name in ["julian", "vance", "rhea"]:
    X, Y, im = at[name]
    canvas.alpha_composite(im, (X, Y))
canvas = canvas.resize((round(W * 1500 / H), 1500), Image.LANCZOS)
canvas.save(OUT, quality=84, method=6)
print("cast", canvas.size, OUT.stat().st_size // 1024, "KB")
for name, (X, Y, im) in at.items():   # tag at the shoulder: centre x, 24% down the figure, as % of the image
    print(name, f"left {100 * (X + im.width / 2) / W:.1f}%", f"top {100 * (Y + 0.24 * im.height) / H:.1f}%",
          f"head {100 * Y / H:.1f}%")
