"""Turn the 4K lineup render into the inner scene for compose_x.py: the seven as dark silhouettes
standing in warm smoke-and-fire glow. Writes renders/lineup/cast_inner.png.
Silhouette matte = how much darker than the glowing backdrop each pixel is.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
src = Image.open(HERE / "renders/lineup/lineup.png").convert("RGB")
W0, H0 = src.size
crop = src.crop((round(0.12 * W0), round(0.30 * H0), round(0.92 * W0), round(0.80 * H0)))
w, h = crop.size
lum = np.asarray(crop.convert("L"), np.float32) / 255
matte = np.clip((0.93 - lum) / 0.22, 0, 1)
matte = np.asarray(Image.fromarray((matte * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255

yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
# glow: brightest low behind the group (a fire just out of frame), fading up into smoke
g = np.exp(-(((xx - 0.52 * w) / (0.55 * w)) ** 2 + ((yy - 0.95 * h) / (0.55 * h)) ** 2))
rng = np.random.default_rng(3)
smoke = Image.fromarray((rng.random((h // 16, w // 16)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
smoke = np.asarray(smoke.filter(ImageFilter.GaussianBlur(w / 90)), np.float32) / 255
glow = np.clip(g * (0.75 + 0.5 * smoke), 0, 1)[..., None] * np.array([1.0, 0.56, 0.24], np.float32)
glow += (0.10 * smoke * np.exp(-((yy - 0.45 * h) / (0.4 * h)) ** 2))[..., None] * np.array([0.9, 0.7, 0.55], np.float32)

# warm rim where a silhouette edge meets the glow
edge = np.clip(matte - np.asarray(Image.fromarray((matte * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)), np.float32) / 255, 0, 1)
out = glow * (1 - matte[..., None]) + np.array([0.025, 0.02, 0.02], np.float32) * matte[..., None]
out += edge[..., None] * g[..., None] * np.array([0.9, 0.5, 0.2], np.float32) * 0.6
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(HERE / "renders/lineup/cast_inner.png")
print("cast_inner", w, h)
