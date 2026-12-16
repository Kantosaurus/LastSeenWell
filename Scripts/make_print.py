"""The printed page on every flat paper thing she can pick up or read (kit material "print": forms, letters, leaflets,
cards, notices): a typed document drawn as shapes only (word blocks, a ruled box, a signature), so a cube face that
shows it turned or mirrored still reads as print. Writes assets/art/print/print_page.png; chapter_kit.mat("print")
imports it. Run with plain python3 (Pillow)."""
import os
import random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1024, 1448                                                    # A4, portrait
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "art", "print", "print_page.png")
PAPER, INK, GREY, RULE, PEN, TEAL = (236, 234, 226), (82, 84, 92), (120, 122, 128), (170, 172, 176), (40, 60, 130), (40, 140, 130)

rng = random.Random(11)
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def words(x0, x1, y, h=8, ink=INK, fill=1.0):
    """One typed line: word blocks with gaps, ending somewhere short of x1 (a ragged right edge)."""
    x, end = x0, x0 + (x1 - x0) * fill
    while x < end:
        w = rng.randint(14, 70)
        d.rectangle((x, y, min(x + w, end), y + h), fill=ink)
        x += w + rng.randint(8, 12)


def para(x0, x1, y, lines, pitch=20):
    for k in range(lines):
        words(x0, x1, y + k * pitch, fill=rng.uniform(0.35, 0.7) if k == lines - 1 else rng.uniform(0.9, 1.0))
    return y + lines * pitch + 18


d.ellipse((80, 70, 130, 120), outline=TEAL, width=7)                 # the Aegis ring, letterhead
words(150, 420, 80, h=16, ink=TEAL)
words(150, 360, 106, h=8, ink=GREY)
for k in range(3):                                                   # the address block, top right
    words(700, 940, 76 + k * 18, h=8, ink=GREY, fill=0.8)
d.line((80, 150, 944, 150), fill=RULE, width=2)
words(80, 620, 190, h=22, fill=0.9)                                  # the title
y = para(80, 944, 250, 4)
d.rectangle((80, y, 944, y + 260), outline=INK, width=2)             # a ruled box of fields
for r in range(1, 6):
    d.line((80, y + r * 43, 944, y + r * 43), fill=RULE, width=1)
d.line((380, y, 380, y + 260), fill=RULE, width=1)
for r in range(6):
    words(96, 340, y + 16 + r * 43, h=9, fill=0.7)
    if rng.random() < 0.75:                                          # filled in by hand, in pen
        n = rng.randint(14, 44)
        d.line([(400 + i * 11, y + 22 + r * 43 + rng.randint(-7, 5)) for i in range(n)], fill=PEN, width=2, joint="curve")
y = para(80, 944, y + 300, 6)
y = para(80, 944, y, 5)
for k in range(4):                                                   # tick boxes
    d.rectangle((80, y + k * 34, 98, y + 18 + k * 34), outline=INK, width=2)
    words(116, 700, y + 4 + k * 34, h=9, fill=rng.uniform(0.5, 0.9))
d.line((84, y + 9, 90, y + 15), fill=PEN, width=3)
d.line((90, y + 15, 100, y - 2), fill=PEN, width=3)
y = para(80, 944, y + 170, 3)
d.line((80, y + 90, 440, y + 90), fill=INK, width=2)                 # signature line and a signature
pts = [(96 + i * 9, y + 70 + rng.randint(-16, 10)) for i in range(34)]
d.line(pts, fill=PEN, width=3, joint="curve")
words(80, 300, y + 104, h=8, ink=GREY)
d.line((600, y + 90, 944, y + 90), fill=INK, width=2)
words(620, 760, y + 64, h=12, ink=PEN)
words(600, 700, y + 104, h=8, ink=GREY)
d.line((80, H - 90, 944, H - 90), fill=RULE, width=1)                # footer
words(80, 520, H - 70, h=7, ink=GREY, fill=0.9)
words(880, 944, H - 70, h=7, ink=GREY)

img = img.filter(ImageFilter.GaussianBlur(0.7))                      # toner on paper, not vector edges
os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.save(OUT)
print("PRINT", OUT, img.size)
