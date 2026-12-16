"""Pictures for the walls (tools/blender/prints.py frames them): holiday photos cut from CC0 Poly Haven panoramas as a
camera would see them, a 福 diamond and a calligraphy scroll for the homes, and the posters of the world's clinics and
offices (a F.A.S.T. stroke poster, hand washing, Aegis), Wren's stall: its lightbox and the boxes on its shelves; the hawker centre's signboards. Writes assets/art/wall/*.png.
Run outside Unreal: python3 -I Scripts/make_wall_art.py [PANO_DIR]   (PANO_DIR holds the tonemapped JPGs:
alps_field, shanghai_bund, spiaggia_di_mondello, umhlanga_sunrise from polyhaven.com, CC0)."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "art", "wall")
FONTS = os.path.join(ROOT, "Content", "Fonts")
NOTO = "/usr/share/fonts/noto"
CJK = "/usr/share/fonts/noto-cjk/NotoSerifCJK-Black.ttc"
PHOTOS = {"photo_alps": ("alps_field", 90, 6), "photo_bund": ("shanghai_bund", 45, 7),
          "photo_bay": ("spiaggia_di_mondello", 135, 5), "photo_sunrise": ("umhlanga_sunrise", 45, 4)}


def font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)


def persp(pano, yaw, pitch, fov, W, H):
    """A pinhole camera's view (fov degrees across) out of an equirectangular panorama."""
    a = np.asarray(pano)
    ph, pw = a.shape[:2]
    f = (W / 2) / np.tan(np.radians(fov) / 2)
    x, y = np.meshgrid(np.arange(W) - W / 2 + 0.5, np.arange(H) - H / 2 + 0.5)
    d = np.stack([x, -y, np.full_like(x, f)], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    p = np.radians(pitch)
    dy = d[..., 1] * np.cos(p) + d[..., 2] * np.sin(p)
    dz = -d[..., 1] * np.sin(p) + d[..., 2] * np.cos(p)
    lon = np.arctan2(d[..., 0], dz) + np.radians(yaw)
    lat = np.arcsin(np.clip(dy, -1, 1))
    u = ((lon / (2 * np.pi) + 0.5) % 1.0) * (pw - 1)
    v = (0.5 - lat / np.pi) * (ph - 1)
    return Image.fromarray(a[v.astype(int), u.astype(int)])


def photos(pano_dir):
    for name, (src, yaw, pitch) in PHOTOS.items():
        im = persp(Image.open(os.path.join(pano_dir, f"{src}.jpg")).convert("RGB"), yaw, pitch, 62, 1024, 768)
        # a print that has hung in a flat for years: a touch warm and faded
        a = np.asarray(im).astype(np.float32) / 255
        a = 0.06 + 0.9 * a * np.array([1.02, 1.0, 0.94])
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f"{name}.png"))


def centred(d, y, text, f, fill, W):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


def fu():
    """The red 福 diamond on every Chinese family's wall. prints.py turns the square card 45 degrees onto its point, so
    the character is drawn turned back the other way: upright on the wall."""
    W = 512
    im = Image.new("RGB", (W, W), (176, 22, 26))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, W - 15, W - 15), outline=(214, 168, 74), width=6)
    d.rectangle((28, 28, W - 29, W - 29), outline=(214, 168, 74), width=2)
    glyph = Image.new("L", (W, W), 0)
    g = ImageDraw.Draw(glyph)
    f = font(CJK, 300, 2)
    box = g.textbbox((0, 0), "福", font=f)
    g.text(((W - box[2] - box[0]) / 2, (W - box[3] - box[1]) / 2), "福", font=f, fill=255)
    im.paste((232, 190, 92), mask=glyph.rotate(45, resample=Image.BICUBIC))
    im.save(os.path.join(OUT, "fu.png"))


def scroll():
    """A hanging scroll: 家和万事兴 (a harmonious family, all things flourish) down rice paper, a red seal under it."""
    W, H = 400, 1200
    im = Image.new("RGB", (W, H), (150, 120, 84))                  # the silk mount
    d = ImageDraw.Draw(im)
    d.rectangle((40, 110, W - 41, H - 130), fill=(236, 228, 206))   # the paper
    rng = np.random.default_rng(3)
    noise = Image.fromarray((rng.normal(0, 6, (H, W)) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    im = Image.blend(im, Image.merge("RGB", (noise,) * 3), 0.05)
    d = ImageDraw.Draw(im)
    f = font(CJK, 150, 2)
    for k, ch in enumerate("家和万事兴"):
        box = d.textbbox((0, 0), ch, font=f)
        d.text(((W - (box[2] - box[0])) / 2 - box[0], 150 + k * 165), ch, font=f, fill=(24, 20, 18))
    d.rectangle((W / 2 + 40, H - 220, W / 2 + 84, H - 176), fill=(178, 34, 30))
    im.save(os.path.join(OUT, "scroll.png"))


def fast():
    """The stroke poster in every A&E and clinic: F.A.S.T., and the line this game is named for."""
    W, H = 900, 1273
    im = Image.new("RGB", (W, H), (250, 248, 244))
    d = ImageDraw.Draw(im)
    red, ink, grey = (200, 16, 46), (28, 30, 36), (90, 94, 104)
    d.rectangle((0, 0, W, 300), fill=red)
    centred(d, 52, "STROKE", font(f"{NOTO}/NotoSans-Black.ttf", 150), (255, 255, 255), W)
    centred(d, 222, "Act F.A.S.T.  Every minute counts.", font(f"{NOTO}/NotoSans-Bold.ttf", 44), (255, 236, 236), W)
    rows = (("F", "Face", "Is one side of the face drooping?"), ("A", "Arm", "Can they raise both arms?"),
            ("S", "Speech", "Is their speech slurred or strange?"), ("T", "Time", "Call 995 immediately."))
    big, head, body = font(f"{NOTO}/NotoSans-Black.ttf", 110), font(f"{NOTO}/NotoSans-Bold.ttf", 56), font(f"{NOTO}/NotoSans-Regular.ttf", 38)
    for k, (L, h, t) in enumerate(rows):
        y = 350 + k * 190
        d.ellipse((60, y, 220, y + 160), fill=red if L == "T" else ink)
        box = d.textbbox((0, 0), L, font=big)
        d.text((140 - (box[2] + box[0]) / 2, y + 80 - (box[3] + box[1]) / 2), L, font=big, fill=(255, 255, 255))
        d.text((260, y + 18), h, font=head, fill=ink)
        d.text((260, y + 92), t, font=body, fill=grey)
    d.rectangle((60, 1125, W - 60, 1129), fill=red)
    centred(d, 1150, "Note the time they were last seen well.", font(f"{NOTO}/NotoSans-Bold.ttf", 40), ink, W)
    im.save(os.path.join(OUT, "poster_fast.png"))


def hands():
    W, H = 900, 1273
    im = Image.new("RGB", (W, H), (236, 246, 248))
    d = ImageDraw.Draw(im)
    teal, ink = (0, 122, 138), (24, 40, 48)
    d.rectangle((0, 0, W, 250), fill=teal)
    centred(d, 50, "Clean hands", font(f"{NOTO}/NotoSans-Black.ttf", 96), (255, 255, 255), W)
    centred(d, 165, "save lives", font(f"{NOTO}/NotoSans-Bold.ttf", 56), (214, 244, 248), W)
    steps = ("Palm to palm", "Back of each hand", "Between the fingers", "Backs of the fingers", "Around each thumb", "Fingertips in the palm")
    num, txt = font(f"{NOTO}/NotoSans-Black.ttf", 64), font(f"{NOTO}/NotoSans-Regular.ttf", 40)
    for k, s in enumerate(steps):
        x, y = (70 if k % 2 == 0 else 470), 300 + (k // 2) * 270
        d.rounded_rectangle((x, y, x + 360, y + 230), 24, fill=(255, 255, 255), outline=(180, 220, 226), width=3)
        d.ellipse((x + 24, y + 24, x + 114, y + 114), fill=teal)
        box = d.textbbox((0, 0), str(k + 1), font=num)
        d.text((x + 69 - (box[2] + box[0]) / 2, y + 69 - (box[3] + box[1]) / 2), str(k + 1), font=num, fill=(255, 255, 255))
        words, line, yy = s.split(), "", y + 132
        for w in words:
            if d.textlength(f"{line} {w}".strip(), font=txt) > 320:
                d.text((x + 24, yy), line, font=txt, fill=ink); yy += 46; line = w
            else:
                line = f"{line} {w}".strip()
        d.text((x + 24, yy), line, font=txt, fill=ink)
    centred(d, 1140, "Wash or rub for 20 seconds.", font(f"{NOTO}/NotoSans-Bold.ttf", 46), teal, W)
    im.save(os.path.join(OUT, "poster_hands.png"))


def aegis(name, line1, line2, small):
    """Aegis Biotech's own posters, in the game's UI type."""
    W, H = 900, 1273
    y = np.linspace(0, 1, H)[:, None, None]
    a = (1 - y) * np.array([16, 26, 40]) + y * np.array([6, 10, 18])
    im = Image.fromarray(np.broadcast_to(a, (H, W, 3)).astype(np.uint8))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W * 0.15, H * 0.18, W * 0.85, H * 0.62), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    im = Image.composite(Image.new("RGB", (W, H), (40, 120, 124)), im, glow.point(lambda v: v * 0.45))
    d = ImageDraw.Draw(im)
    teal = (92, 214, 196)
    d.ellipse((W / 2 - 150, 300, W / 2 + 150, 600), outline=teal, width=4)
    d.ellipse((W / 2 - 100, 350, W / 2 + 100, 550), outline=(92, 214, 196, 120), width=2)
    mark = font(f"{FONTS}/KineksText-SemiBold.ttf", 64)
    x, text = 0, "A E G I S"
    centred(d, 140, text, mark, (236, 240, 244), W)
    big = font(f"{FONTS}/Mesagni-DisplayRegular.otf", 76)
    centred(d, 700, line1, big, (240, 244, 246), W)
    centred(d, 800, line2, big, (240, 244, 246), W)
    d.rectangle((W / 2 - 60, 930, W / 2 + 60, 933), fill=teal)
    centred(d, 970, small, font(f"{FONTS}/KineksText-Regular.ttf", 32), (150, 170, 184), W)
    centred(d, 1180, "Aegis Biotech · Licensed continuity care", font(f"{FONTS}/KineksText-Light.ttf", 26), (110, 128, 140), W)
    im.save(os.path.join(OUT, f"{name}.png"))


SANS_CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"   # index 2: Simplified Chinese


def stall_sign():
    """Wren's lightbox over the counter (Ch07): W. Lim's name, 手机维修 (phone repair), what the stall does."""
    W, H = 2048, 512
    im = Image.new("RGB", (W, H), (246, 248, 250))
    d = ImageDraw.Draw(im)
    red, navy = (214, 28, 40), (22, 36, 74)
    d.rectangle((0, 0, 470, H), fill=red)
    d.rounded_rectangle((165, 70, 305, 330), 22, outline=(255, 255, 255), width=14)   # a phone, a crack across it
    d.line((190, 130, 250, 200, 225, 250, 285, 300), fill=(255, 255, 255), width=8)
    d.ellipse((222, 300, 248, 318), fill=(255, 255, 255))
    centred_in(d, (0, 370, 470, 470), "手机维修", font(SANS_CJK, 86, 2), (255, 255, 255))
    name = font(f"{NOTO}/NotoSans-Black.ttf", 210)
    d.text((540, 50), "W. LIM", font=name, fill=navy)
    d.text((540 + d.textlength("W. LIM", font=name) + 50, 112), "MOBILE", font=font(f"{NOTO}/NotoSans-Black.ttf", 140), fill=red)
    d.rectangle((540, 318, W - 60, 324), fill=navy)
    d.text((540, 350), "SCREEN · BATTERY · WATER DAMAGE · DATA RECOVERY", font=font(f"{NOTO}/NotoSans-Bold.ttf", 50), fill=navy)
    d.text((540, 432), "配件  ·  Same-day repair  ·  #03-47", font=font(SANS_CJK, 46, 2), fill=(96, 104, 122))
    im.save(os.path.join(OUT, "stall_sign.png"))


def centred_in(d, box, text, f, fill):
    b = d.textbbox((0, 0), text, font=f)
    d.text(((box[0] + box[2] - b[2] - b[0]) / 2, (box[1] + box[3] - b[3] - b[1]) / 2), text, font=f, fill=fill)


def phone_stock():
    """The fronts of the boxes on Wren's shelves, one 1024 x 512 atlas (tools/blender/prints.py maps it): three phone
    boxes (black, white, navy; a holiday photo for the wallpaper), an earbuds box and a carded cable."""
    W, H = 1024, 512
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (bg, ink, wall, name) in enumerate((((18, 18, 20), (236, 236, 236), "photo_bay", "NOVA 12"),
                                               ((242, 242, 240), (30, 30, 34), "photo_sunrise", "Q8 Pro"),
                                               ((20, 34, 70), (226, 232, 244), "photo_alps", "ORBIT 5G"))):
        x0 = k * 256
        d.rectangle((x0, 0, x0 + 255, H), fill=bg)
        ph = (x0 + 58, 70, x0 + 198, 380)                              # the phone on its box, the screen lit
        d.rounded_rectangle(ph, 20, fill=(12, 12, 14))
        shot = Image.open(os.path.join(OUT, f"{wall}.png")).convert("RGB")
        sw, sh = ph[2] - ph[0] - 12, ph[3] - ph[1] - 12
        shot = shot.crop((shot.width // 2 - shot.height * sw // sh // 2, 0, shot.width // 2 + shot.height * sw // sh // 2, shot.height)).resize((sw, sh))
        mask = Image.new("L", (sw, sh), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), 14, fill=255)
        im.paste(shot, (ph[0] + 6, ph[1] + 6), mask)
        centred_in(d, (x0, 410, x0 + 256, 460), name, font(f"{NOTO}/NotoSans-Bold.ttf", 34), ink)
    d.rectangle((768, 0, W, 255), fill=(244, 244, 244))               # earbuds
    for cx in (845, 945):
        d.ellipse((cx - 30, 70, cx + 30, 130), fill=(255, 255, 255), outline=(200, 200, 204), width=3)
        d.rounded_rectangle((cx - 9, 120, cx + 9, 190), 9, fill=(255, 255, 255), outline=(200, 200, 204), width=3)
    centred_in(d, (768, 200, W, 245), "BUDS air", font(f"{NOTO}/NotoSans-Bold.ttf", 28), (40, 40, 46))
    d.rectangle((768, 256, W, H), fill=(250, 250, 250))                 # a cable on its card, a red header
    d.rectangle((768, 256, W, 316), fill=(214, 28, 40))
    centred_in(d, (768, 256, W, 316), "USB-C  1 m", font(f"{NOTO}/NotoSans-Black.ttf", 32), (255, 255, 255))
    d.ellipse((826, 340, 966, 480), outline=(30, 30, 34), width=10)
    d.ellipse((846, 360, 946, 460), outline=(30, 30, 34), width=6)
    im.save(os.path.join(OUT, "phone_stock.png"))


HAWKER = (((196, 22, 30), (255, 214, 64), "鸡饭", "CHICKEN RICE", "Roasted · Steamed · Char Siew", "#01-12"),
          ((24, 24, 26), (255, 140, 40), "炒粿条", "CHAR KWAY TEOW", "Fried Carrot Cake · Oyster Omelette", "#01-13"),
          ((18, 110, 70), (255, 255, 255), "", "MEE SIAM · MEE REBUS", "Nasi Lemak · Lontong · Mee Goreng", "#01-14"),
          ((240, 196, 40), (90, 40, 20), "鱼圆面", "FISHBALL NOODLE", "Bak Chor Mee · Laksa · Wanton Mee", "#01-15"),
          ((20, 70, 150), (255, 255, 255), "饮料", "DRINKS", "Kopi · Teh · Milo · Bandung · Sugarcane", "#01-16"))


def hawker_signs():
    """The lit signboards over a hawker centre's stalls (Ch06), five to an atlas of 1536 x 1536, one 1536 x 300 row each
    (tools/blender/prints.py cuts lsw_hawker_sign0-4 out of it)."""
    W = 1536
    im = Image.new("RGB", (W, W), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (bg, ink, zh, en, sub, no) in enumerate(HAWKER):
        y = k * 300
        d.rectangle((0, y, W, y + 299), fill=bg)
        x = 60
        if zh:
            f = font(SANS_CJK, 150 if len(zh) < 3 else 120, 2)
            d.text((x, y + (40 if len(zh) < 3 else 60)), zh, font=f, fill=ink)
            x += d.textlength(zh, font=f) + 50
        fit = lambda path, size, text, room: next(font(path, z) for z in range(size, 20, -2) if d.textlength(text, font=font(path, z)) <= room)
        d.text((x, y + 52), en, font=fit(f"{NOTO}/NotoSans-Black.ttf", 104, en, W - 60 - x), fill=ink)
        d.text((x + 4, y + 200), sub, font=fit(f"{NOTO}/NotoSans-Bold.ttf", 44, sub, W - 270 - x), fill=ink)
        d.rounded_rectangle((W - 230, y + 200, W - 50, y + 262), 10, fill=(255, 255, 255))
        centred_in(d, (W - 230, y + 200, W - 50, y + 262), no, font(f"{NOTO}/NotoSans-Bold.ttf", 38), (30, 30, 34))
    im.save(os.path.join(OUT, "hawker_signs.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:]:                     # no panoramas given: keep the photos already cut
        photos(sys.argv[1])
    fu()
    scroll()
    fast()
    hands()
    aegis("poster_aegis", "Every first day,", "kept safe.", "Farewell sessions · Calibration · Return Night")
    aegis("poster_fidelity", "Fidelity", "is care.", "Flag drift early. Your unit remembers for you.")
    stall_sign()
    phone_stock()
    hawker_signs()
    print("wall art:", sorted(os.listdir(OUT)))
