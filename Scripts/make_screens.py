"""The picture on every lit screen (kit material "screen"): an Aegis console, drawn as shapes only (no words, so a
cube face that shows it turned or mirrored still reads). Writes assets/art/screens/screen_ui.png; Scripts/screen_material.py
imports it. Run with plain python3 (Pillow)."""
import os
import random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1024, 640
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "art", "screens", "screen_ui.png")
BG, PANEL, BAR, DIM, TEAL, AMBER = (8, 16, 22), (17, 31, 40), (150, 168, 176), (70, 88, 98), (70, 205, 190), (225, 170, 70)

rng = random.Random(7)
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.rectangle((0, 0, W, 44), fill=(12, 24, 32))                        # header
d.ellipse((18, 12, 38, 32), outline=TEAL, width=3)                  # the Aegis ring
for i in range(4):
    d.rounded_rectangle((60 + i * 90, 17, 130 + i * 90, 27), 4, fill=DIM if i else BAR)
d.rectangle((0, 44, 70, H), fill=(11, 21, 28))                      # side rail
for i in range(6):
    d.rounded_rectangle((20, 78 + i * 62, 50, 108 + i * 62), 6, fill=TEAL if i == 1 else DIM)


def card(x0, y0, x1, y1, rows, accent=None):
    d.rounded_rectangle((x0, y0, x1, y1), 10, fill=PANEL)
    d.rounded_rectangle((x0 + 18, y0 + 18, x0 + 18 + (x1 - x0) * 0.35, y0 + 30), 5, fill=BAR)
    for r in range(rows):
        y = y0 + 52 + r * 26
        if y > y1 - 22:
            break
        w = (x1 - x0 - 36) * rng.uniform(0.35, 0.9)
        d.rounded_rectangle((x0 + 18, y, x0 + 18 + w, y + 9), 4, fill=DIM)
        if accent and r % 3 == 0:
            d.ellipse((x1 - 34, y - 3, x1 - 18, y + 13), fill=accent)


card(94, 66, 500, 300, 8, TEAL)
card(520, 66, 1004, 300, 0)
pts = [(560 + i * 20, 250 - 70 * abs(((i * 37) % 23) / 23 - 0.4) - i * 2.2) for i in range(22)]  # a trace
d.line(pts, fill=TEAL, width=4, joint="curve")
for x, y in pts[::3]:
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=TEAL)
card(94, 320, 360, 612, 9)
card(380, 320, 690, 612, 9, AMBER)
card(710, 320, 1004, 612, 0)
for i in range(7):  # a bar chart
    h = rng.uniform(40, 190)
    d.rounded_rectangle((740 + i * 36, 590 - h, 764 + i * 36, 590), 5, fill=TEAL if i == 5 else DIM)
glow = img.filter(ImageFilter.GaussianBlur(6))                      # a little bloom off the glass
img = Image.blend(img, glow, 0.25)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.save(OUT)
print("wrote", OUT)

# A frosted pane by day (kit material "day": a window with another set behind it). A flat glow read as a white board:
# through reeded glass you see the sky's gradient, the blur of the trees and blocks outside and the glass's own grain.
FW, FH = 512, 512
sky = Image.new("RGB", (FW, FH))
sd = ImageDraw.Draw(sky)
for y in range(FH):                                                   # bright overcast at the top, greyer near the sill
    t = y / FH
    sd.line((0, y, FW, y), fill=(int(246 - 40 * t * t), int(249 - 34 * t * t), int(255 - 30 * t * t)))
for _ in range(9):                                                    # a block's pale face, then the trees' canopy
    x, w = rng.uniform(-40, FW), rng.uniform(80, 200)
    sd.rectangle((x, FH * rng.uniform(0.35, 0.5), x + w, FH), fill=(206, 208, 204))
for _ in range(26):
    x, y, r = rng.uniform(-40, FW + 40), FH * rng.uniform(0.62, 0.95), rng.uniform(30, 80)
    sd.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=(118 + rng.randint(-12, 12), 142 + rng.randint(-12, 12), 112))
sky = sky.filter(ImageFilter.GaussianBlur(22))                         # the frosting
grain = Image.effect_noise((FW, FH), 18).convert("RGB").filter(ImageFilter.GaussianBlur(0.6))
reed = Image.new("RGB", (FW, FH))
rd = ImageDraw.Draw(reed)
for x in range(FW):                                                   # vertical reeds catching the light
    v = int(128 + 22 * __import__("math").sin(x / FW * 2 * 3.14159 * 64))
    rd.line((x, 0, x, FH), fill=(v, v, v))
frost = Image.blend(Image.blend(sky, grain, 0.06), reed, 0.07)
FROST = os.path.join(os.path.dirname(OUT), "frosted_day.png")
frost.save(FROST)
print("wrote", FROST)
