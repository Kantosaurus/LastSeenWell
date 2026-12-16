"""Set dressers for homes, estates and public places: Part A of design/art/location-references.md
(plus Part B section 11 for the condominium). Called as dress(ch, area, kind, seed=0) from sets.py.

Each dresser lays real-sized props along the walls or edges (cm, Z up, floor z=0), puts down two to four
things to look at, and adds signs of life. Section numbers in the docstrings are the reference sections.

Composite objects (a table is a top and a leg) are checked once, as a whole, with sets_common.keep_clear
and then laid down part by part with the Dresser's names: Dresser.prop alone would refuse the second part,
because keep_clear compares footprints, not heights. An object keeps `margin` (default 60 cm) off the
story's things, people, cameras and player start, and GAP off other dressing.
"""
import functools
import json
import math
import os
import random
import re

from places import PLACES, look_at
from sets_common import (Dresser, keep_clear, story_points, facing, FAB_WATER, FAB_HELP, FAB_SHELTER, FAB_POT, FAB_PAN,
                         FAB_BOWL, FAB_MUG, FAB_TEAPOT, FAB_PLATE, FAB_GLASS, FAB_RACK)

GAP = 2.0          # cm between two pieces of dressing
HIGH = 120.0       # an object wholly above this (wall-hung, ceiling) keeps only LOW_MARGIN off the story
LOW_MARGIN = 15.0
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
TURN = {"N": "E", "E": "S", "S": "W", "W": "N"}   # the wall on your left as you come in through `key`
KEEP_LEFT = {"N": -1, "S": 1, "E": 1, "W": -1}  # Singapore keeps left: the _pass sign that puts wall `side` on a vehicle's left


# ---------------- geometry ----------------
def _len(A, side):
    return A.w if side in "NS" else A.d


def _sides(A, opts):
    """(entry, back, left, right) walls; entry is opts['entry'] or the side of the first opening."""
    e = opts.get("entry") or (A.openings[0]["side"] if A.openings else "S")
    return e, OPP[e], TURN[e], OPP[TURN[e]]


def _near(entry, k):
    """t for something k cm from the entry end of a side wall (the left or right wall)."""
    return k if entry in "SW" else -k


def _far(entry, k):
    return -k if entry in "SW" else k


def _fp(A, side, t, w, d, inset=0.0):
    """Footprint (x0, y0, x1, y1) of a thing w wide along wall `side` and d deep out from it, t cm along the
    wall from its low end (None: centred; negative: |t| from the high end), `inset` cm off the wall."""
    L = _len(A, side)
    t = (L - w) / 2 if t is None else (L + t - w if t < 0 else t)
    if side == "S":
        return (A.x0 + t, A.y0 + inset, A.x0 + t + w, A.y0 + inset + d)
    if side == "N":
        return (A.x0 + t, A.y1 - inset - d, A.x0 + t + w, A.y1 - inset)
    if side == "W":
        return (A.x0 + inset, A.y0 + t, A.x0 + inset + d, A.y0 + t + w)
    return (A.x1 - inset - d, A.y0 + t, A.x1 - inset, A.y0 + t + w)


def _sq(x, y, sx, sy):
    return (x - sx / 2, y - sy / 2, x + sx / 2, y + sy / 2)


def _c(fp):
    return ((fp[0] + fp[2]) / 2, (fp[1] + fp[3]) / 2)


def _sz(side, w, d):
    return (w, d) if side in "NS" else (d, w)


def _strip(fp, side, d):
    """The part of footprint fp within d of its `side` edge."""
    x0, y0, x1, y1 = fp
    return {"S": (x0, y0, x1, y0 + d), "N": (x0, y1 - d, x1, y1), "W": (x0, y0, x0 + d, y1), "E": (x1 - d, y0, x1, y1)}[side]


def _seg(fp, side, a, b):
    """The part of fp between fractions a and b along wall `side`."""
    x0, y0, x1, y1 = fp
    if side in "NS":
        return (x0 + a * (x1 - x0), y0, x0 + b * (x1 - x0), y1)
    return (x0, y0 + a * (y1 - y0), x1, y0 + b * (y1 - y0))


def _dot(fp, side, a, s):
    """A square of side s centred a of the way along fp (on its middle line)."""
    return _sq(*_c(_seg(fp, side, a, a)), s, s)


def _inset(fp, k):
    return (fp[0] + k, fp[1] + k, fp[2] - k, fp[3] - k)


def _slab(fp, z0, z1, mat, shape="box"):
    return ((fp[0], fp[1], z0), (fp[2], fp[3], z1), mat, shape)


def _depth(fp, side):
    """How far fp reaches out from its `side` edge (the wall it backs on)."""
    return fp[3] - fp[1] if side in "NS" else fp[2] - fp[0]


def _along(fp, side):
    return fp[2] - fp[0] if side in "NS" else fp[3] - fp[1]


def _slice(fp, side, d0, d1):
    """The part of fp from d0 to d1 cm out from its `side` edge."""
    return _strip(_strip(fp, side, d1), OPP[side], d1 - d0)


# ---------------- placing ----------------
def _place(ch, area):
    return PLACES.get((ch.rooms.get(area) or ch.grounds.get(area) or {}).get("place"), {})


def _begin(ch, area, kind, seed, opts, margin=60.0):
    D = Dresser(ch, area, kind, seed)
    A = D.area   # only this area's story: a camera behind the wall in the next room kept this side's shelves off it
    D.story = [b for b in story_points(ch, (f"{area}_Sig",)) if A.x0 - 5 <= (b[0] + b[2]) / 2 <= A.x1 + 5 and A.y0 - 5 <= (b[1] + b[3]) / 2 <= A.y1 + 5]
    D.margin, D.count, D.looks = opts.get("margin", margin), 0, 0
    _STYLE.clear()
    _STYLE.update(_place(ch, area).get("models", {}))
    D.life0 = len(ch.motions) + len(ch.walkers)
    return D


def _done(D):
    return {"props": D.count, "examines": D.looks, "skipped": D.skipped,
            "life": len(D.ch.motions) + len(D.ch.walkers) - D.life0}


def _blocks_window(D, parts):
    """True if a part stands against one of the area's windows and rises above its sill."""
    A = D.area
    for w in D.ch.windows:
        if w["room"] != A.name:
            continue
        s = w["side"]
        for lo, hi, _, _ in parts:
            u0, u1 = (lo[0], hi[0]) if s in "NS" else (lo[1], hi[1])
            near = {"W": lo[0] < A.x0 + 40, "E": hi[0] > A.x1 - 40, "S": lo[1] < A.y0 + 40, "N": hi[1] > A.y1 - 40}[s]
            if near and hi[2] > w["z0"] + 5 and u0 < w["b"] - 15 and w["a"] + 15 < u1:   # a frame's width of overlap is fine
                return True
    return False


def _free(D, parts):
    if not any("plant" in str(p[3]).lower() or p[2] == "green" for p in parts) and _blocks_window(D, parts):   # a plant by a window is fine
        return False
    x0, y0 = min(p[0][0] for p in parts), min(p[0][1] for p in parts)
    x1, y1 = max(p[1][0] for p in parts), max(p[1][1] for p in parts)
    m = LOW_MARGIN if min(p[0][2] for p in parts) >= HIGH else D.margin
    return keep_clear(D.ch, D.area, (x0, y0, 0), (x1, y1, 1), GAP) and not any(
        x0 < c + m and a - m < x1 and y0 < d + m and b - m < y1 for a, b, c, d in D.story)


def _put(D, base, parts, check=None):
    """One object of parts [(lo, hi, mat, shape)], placed whole or not at all; check: the parts that must be clear of
    everything (a street lamp's pole, not its arm over the road), if not all of them."""
    if not _free(D, check or parts):
        D.skipped += 1
        return False
    for lo, hi, mat, shape in parts:
        D.ch.prop(D._name(base), lo, hi, mat, shape)
    D.count += 1
    return True


def _one(D, base, fp, z0, z1, mat, shape="box"):
    return _put(D, base, [_slab(fp, z0, z1, mat, shape)])


def _look(D, base, fp, z0, z1, line, mat="paper", dress=(), shape="box"):
    """A thing to look at filling fp from z0 to z1, and the dressing it sits on or in, placed together."""
    if not _free(D, [_slab(fp, z0, z1, mat, shape), *dress]):
        D.skipped += 1
        return False
    size = (fp[2] - fp[0], fp[3] - fp[1], z1 - z0)
    if not D.examine(base, (*_c(fp), (z0 + z1) / 2), line, size=size, mat=mat, shape=shape):
        return False
    for lo, hi, m, s in dress:
        D.ch.prop(D._name(base), lo, hi, m, s)
    D.looks += 1
    return True


# ---------------- furniture ----------------
# Each piece keeps the footprint and height of the single box it replaced: one Blender model (_fit) stretched to fill
# it, or a Fab / Poly Haven one (_model) at its own proportions. A piece that backs on a wall takes that wall as
# `side`: its front is OPP[side].
BOOKS = ("red", "blue", "green", "paper", "orange", "teal", "dark", "yellow", "cardboard")
_CM = "/Game/Custom/Models"


def _fit(kind, fp, side, z0, z1, tint="", **slots):
    """One part: the Blender model lsw_<kind> (tools/blender/: cabinetry, homegoods, office, clinic, structures, market,
    fixtures, street; all made front "N") stretched to fill fp from z0 to z1, its back to wall `side` and its front to
    OPP[side]. tint recolours every slot, slots (Body="wood", Top="worktop") the ones named; place palettes apply."""
    marks = tint or ",".join(f"{k}={v}" for k, v in slots.items())
    mat = tint or next(iter(slots.values()), "metal")
    return _slab(fp, z0, z1, mat, f"{_CM}/lsw_{kind}/@{_YAW[OPP[side]]}!" + (f"#{marks}" if marks else ""))


def _piece(fp, side, a, w, d, d0=0.0):
    """A piece w wide centred a of the way along fp, from d0 to d0 + d out from its `side` edge."""
    L = _along(fp, side)
    return _slice(_seg(fp, side, a - w / 2 / L, a + w / 2 / L), side, d0, d0 + d)


def _long(fp):
    """The wall side a free-standing piece backs on so that its width runs along fp's long side."""
    return "S" if fp[2] - fp[0] >= fp[3] - fp[1] else "W"


def _cabinet(fp, side, h, mat="wood", doors=2, drawer=False, top=None):
    """A cupboard on wall `side`, h high: doors under a top, a drawer band over the doors, or (doors=0) open shelves."""
    if not doors:
        return [_fit("shelf_unit", fp, side, 0, h, Body=mat)]
    return [_fit("cabinet_drawers" if drawer else "cabinet", fp, side, 0, h, Body=mat, Top=top or mat)]


def _counter(fp, side, h=88, body="cabinet", top="worktop", sink=False):
    """A kitchen base unit on wall `side`, its worktop 2 cm over the front: a drawer over one door, two from 70 cm;
    sink=True lets a steel bowl and drainer into the worktop."""
    kind = "sink_unit" if sink else "base_unit2" if _along(fp, side) >= 70 else "base_unit"
    return [_fit(kind, fp, side, 0, h, Body=body, Top=top)]


def _carcass(fp, side, body="cabinet"):
    """A kitchen base unit with no worktop, 84 high and 2 cm short of fp's front: one worktop goes over a run of them."""
    return [_fit("base_carcass2" if _along(fp, side) >= 70 else "base_carcass", _strip(fp, side, _depth(fp, side) - 2), side, 0, 84, Body=body)]


def _wall_unit(fp, side, z0, z1, d=35, mat="cabinet"):
    """A wall cabinet d deep over a base unit, one door or two from 70 cm."""
    return [_fit("wall_unit2" if _along(fp, side) >= 70 else "wall_unit", _strip(fp, side, d), side, z0, z1, Body=mat)]


def _table(x, y, w, d, h=75, mat="wood", shape="box", leg="metal"):
    """A table w x d: round (shape "cylinder") a terrazzo chess table (concrete), a banquet table from 110 cm or a
    hawker table; square, a wooden one on four legs (leg wood) or a laminate one on steel tubes."""
    fp = _sq(x, y, w, d)
    if shape == "cylinder":
        kind = "chess_table" if mat == "concrete" else "round_table" if max(w, d) >= 110 else "hawker_table"
        return [_fit(kind, fp, "S", 0, h, **({} if mat == "concrete" else {"Top": mat}))]
    if leg in ("wood", "oak"):
        return [_fit("table", fp, _long(fp), 0, h, Top=mat, Leg=leg)]
    return [_fit("table_metal", fp, _long(fp), 0, h, Top=mat)]


_STOOLS = {"concrete": ("drum_stool", ""), "red": ("plastic_stool", ""), "fabric": ("padded_bench", "Fabric")}


def _stool(x, y, face=None, r=17, h=45, mat="concrete"):
    """A stool of radius r: a waisted terrazzo drum (concrete), the red plastic one under every HDB sink (red), a
    cushion on four legs (fabric), otherwise a hawker stool on its pole, its seat in mat."""
    kind, slot = _STOOLS.get(mat, ("hawker_stool", "Seat"))
    return [_fit(kind, _sq(x, y, 2 * r, 2 * r), OPP[face] if face else "S", 0, h, **({slot: mat} if slot else {}))]


def _chair(x, y, face, mat="red", back=88):
    """A chair facing `face` at (x, y): a wooden dining chair (wood, oak), otherwise a moulded plastic monobloc in mat.
    Either one part, standing in about 54 x 54."""
    if mat in ("wood", "oak"):
        return [_model("chair", _sq(x, y, 54, 57), face, mat=mat)]
    lo, hi, m, shape = _model("monobloc", _sq(x, y, 54, 54), face, mat=mat)
    return [(lo, hi, m, f"{shape}#{mat}")]


def _face(dx, dy):
    return ("E" if dx > 0 else "W") if abs(dx) >= abs(dy) else ("N" if dy > 0 else "S")


def _ring(x, y, n, r, seat, a0=45.0, **kw):
    """n seats round (x, y) at radius r, each facing the middle."""
    out = []
    for k in range(n):
        a = math.radians(a0 + 360.0 * k / n)
        sx, sy = x + r * math.cos(a), y + r * math.sin(a)
        out += seat(sx, sy, _face(x - sx, y - sy), **kw)
    return out


def _sofa(fp, side, mat="fabric", pillow="orange"):
    """A sofa on wall `side`: a three-seater from 170 cm along, else a two-seater, at its own proportions; throw
    pillows on the long one."""
    long = _along(fp, side) >= 170
    parts = [_model("sofa_modern" if long else "sofa", fp, OPP[side], grow=1.15, mat=mat)]
    if pillow and long:
        parts.append(_model("pillows", _piece(fp, side, 0.25, 70, 40, 18), OPP[side], 40, mat=pillow))
    return parts


def _bench(fp, side, h=45, mat="wood", leg="metal"):
    """A bench along wall `side`: timber slats on cast-iron ends (a padded one when mat is fabric)."""
    if mat == "fabric":
        return [_fit("padded_bench", fp, side, 0, h, Fabric=mat)]
    return [_fit("bench", fp, side, 0, h, Slat=mat)]


def _desk(fp, side, h=75, mat="wood"):
    """A desk or dressing table on wall `side`: top, panel ends, a modesty panel, a drawer pedestal."""
    return [_fit("desk", fp, side, 0, h, Top=mat, Body=mat)]


def _clothed(fp, h=75, cloth="linen"):
    """A folding table under a cloth that falls to 30 cm above the floor, its legs showing below."""
    return [_fit("clothed_table", fp, _long(fp), 0, h, Cloth=cloth)]


def _monitor(fp, side, z, a=0.5, w=0.4):
    """A flat monitor standing on a desk on wall `side` at height z, centred a along it, w of its length wide."""
    return [_fit("monitor", _piece(fp, side, a, w * _along(fp, side), 18, 2), side, z, z + 45)]


def _washer(fp, side):
    """A top-loading washing machine on wall `side`, 85 high."""
    return [_fit("washer", fp, side, 0, 85)]


def _shelf(D, fp, side, h, tiers=5, mat="metal", goods="paper"):
    """Open shelving on wall `side`, h high: a wooden bookcase (wood, oak; four tiers or five) or steel shelving, and
    on each board two runs of goods: books in mixed colours in the bookcase, boxes of `goods` on the steel, or, if
    `goods` is a MODELS kind, that model in a row. The models' boards (tools/blender/cabinetry.py) have their tops at
    10 + k (180 - 12) / tiers cm of their 180, scaled to h."""
    wooden = mat in ("wood", "oak")
    tiers = 4 if wooden and tiers <= 4 else 5
    kind = ("shelf_unit4" if tiers == 4 else "shelf_unit") if wooden else "shelf_open"
    dep, s, yaw = _depth(fp, side), h / 180, _YAW[OPP[side]]
    pitch = 168 / tiers * s
    parts = [_fit(kind, fp, side, 0, h, Body=mat) if wooden else _fit(kind, fp, side, 0, h, Frame=mat, Board=mat)]
    for k in range(tiers):
        z, a = (10 + k * 168 / tiers) * s, D.rng.uniform(0.05, 0.25)
        if goods in MODELS:   # boxed stock (a model of one shelf's run), side by side, a gap where one sold
            L, w = _along(fp, side), MODELS[goods][1][0] + 2
            for j in range(int((L - 6) // w)):
                if D.rng.random() < 0.85:
                    parts.append(_model(goods, _strip(_seg(fp, side, (3 + j * w) / L, (3 + j * w + w - 2) / L), side, dep * 0.9), OPP[side], z))
            continue
        for j in range(2):
            b = min(a + D.rng.uniform(0.15, 0.35), 0.95)
            run = _strip(_seg(fp, side, a, b), side, dep * 0.8)
            top = z + D.rng.uniform(0.45, 0.85) * min(pitch - 4, 32)
            if wooden:
                c = [D.rng.choice(BOOKS) for _ in range(2)]
                parts.append(_slab(run, z, top, c[0], f"{_CM}/lsw_book_row/@{yaw}!#Book1={c[0]},Book3={c[1]}"))
            else:
                parts.append(_slab(run, z, top, goods, f"{_CM}/lsw_box_row/@{yaw}!" + ("" if goods in ("paper", "cardboard") else f"#Box={goods}")))
            a = b + D.rng.uniform(0.03, 0.1)
            if a > 0.8:
                break
    return parts


# Fab furniture (Scripts/import_apartment_kit.py; the two UE packs come in through the editor's Fab panel): path, size
# at yaw 0 (x, y, z cm) and the way its front faces at yaw 0, read off renders from four sides.
_JP, _FF, _AK = "/Game/JapaneseFurniture_Modern/Assets", "/Game/FreeFurniturePack/Meshes", "/Game/Fab/ApartmentKit"
MODELS = {
    "sofa": (f"{_JP}/Sofa/SM_Sofa_01", (126, 64, 73), "N"),
    "armchair": (f"{_JP}/Sofa/SM_Sofa_01_Narrow", (66, 64, 73), "N"),
    "chair": (f"{_AK}/Kitchen/ap_dining_chair/StaticMeshes/ap_dining_chair", (46, 57, 84), "N"),
    "table": (f"{_JP}/Tables/SM_Table_01", (120, 80, 70), "N"),
    "tv_stand": (f"{_JP}/StorageShelves/SM_TV_Stand_01_170", (170, 35, 45), "N"),
    "tv": (f"{_FF}/SM_TV", (150, 24, 96), "N"),
    "sideboard": (f"{_JP}/StorageShelves/SM_Sideboard_01_90", (93, 35, 80), "N"),
    "nightstand": (f"{_AK}/Bedroom/ap_nightstand/StaticMeshes/ap_nightstand", (45, 40, 52), "N"),
    "side_table": (f"{_AK}/Living/ap_side_table/StaticMeshes/ap_side_table", (45, 45, 55), "N"),
    "floor_lamp": (f"{_AK}/Living/ap_floor_lamp/StaticMeshes/ap_floor_lamp", (45, 45, 162), "N"),
    "plant": (f"{_AK}/Living/ap_plant_cactus/StaticMeshes/ap_plant_cactus", (29, 22, 53), "N"),
    "toilet": (f"{_FF}/SM_Toilet", (44, 69, 79), "N"),
    "bed": (f"{_JP}/Bed/SM_Bed_01_140_Double", (140, 221, 70), "N"),          # foot at +Y: "front" is the foot
    "bookshelf": (f"{_JP}/Shelves/SM_Bookshelf_01", (83, 35, 183), "N"),
}
# Made here in Blender (tools/blender/*.py → assets/blender, imported to /Game/Custom by import_polyhaven.py).
MODELS.update({"piano_up": ("/Game/Custom/Models/lsw_piano/", (154, 65, 128), "N"),
               "coffin": ("/Game/Custom/Models/lsw_coffin/", (68, 202, 85), "N"),
               "cradle": ("/Game/Custom/Models/lsw_cradle/", (162, 162, 60), "N"),
               "escalator": ("/Game/Custom/Models/lsw_escalator/", (102, 907, 525), "N"),   # "front": the boarding end
               "drone": ("/Game/Custom/Models/lsw_drone/", (52, 52, 20), "N"),
               "tote": ("/Game/Custom/Models/lsw_tote/", (38, 15, 38), "N"),
               "calendar": ("/Game/Custom/Models/lsw_calendar/", (26, 3, 37), "N"),
               # tools/blender/prints.py: what hangs on the walls (pictures from Scripts/make_wall_art.py)
               **{p: (f"/Game/Custom/Models/lsw_{p}/", (56, 2.4, 45), "N") for p in ("photo_alps", "photo_bund", "photo_bay", "photo_sunrise")},
               **{p: (f"/Game/Custom/Models/lsw_{p}/", (44.4, 1.1, 61.8), "N") for p in ("poster_fast", "poster_hands", "poster_aegis", "poster_fidelity")},
               "fu": ("/Game/Custom/Models/lsw_fu/", (42.4, 0.4, 48.4), "N"),
    "stall_sign": ("/Game/Custom/Models/lsw_stall_sign/", (200, 10, 50), "N"),
    "phone_stock": ("/Game/Custom/Models/lsw_phone_stock/", (36, 18, 16.5), "N"),
    **{f"hawker_sign{k}": (f"/Game/Custom/Models/lsw_hawker_sign{k}/", (300, 8, 60), "N") for k in range(5)},
    "hawker_kit": ("/Game/Custom/Models/lsw_hawker_kit/", (140, 50, 45), "N"),   # wok, stock pot, bowls (tools/blender/hawker_kit.py)
               "scroll": ("/Game/Custom/Models/lsw_scroll/", (50, 2.7, 124), "N"),
               # KitBash3D City Cars sedan (Envato, Scripts/import_kb3d_sedan.py), right-hand drive, nose +Y; the source is 1.3x
               # life size, so the size here is a real saloon's and the kit's fit scales it down. Paints: MI_carpaint_<colour>
               **{f"sedan_{c}": (f"/Game/Envato/KB3D_Sedan/#KB3D_CEV_SedanExteriorBody=carpaint_{c}", (179, 459, 150), "N")
                  for c in ("red", "white", "blue", "dark")},
               "sedan": ("/Game/Envato/KB3D_Sedan/#KB3D_CEV_SedanExteriorBody=carpaint_silver", (179, 459, 150), "N")})
# CC0 Poly Haven models (Scripts/fetch_polyhaven.py, import_polyhaven.py): a folder path is the model in all its parts.
_PHM = "/Game/PolyHaven/Models"
_TREE = f"{_PHM}/jacaranda_tree/"
MODELS.update({k: (f"{_PHM}/{a}/", size, front) for k, (a, size, front) in {
    "ph_armchair": ("ArmChair_01", (85, 77, 107), "N"), "rocking_chair": ("Rockingchair_01", (71, 83, 99), "N"),
    "ph_sofa": ("Sofa_01", (157, 66, 80), "N"), "crt_tv": ("Television_01", (60, 47, 46), "N"),
    "boombox": ("boombox", (72, 19, 47), "N"), "ceiling_fan": ("ceiling_fan", (146, 146, 52), "N"),
    "cn_armchair": ("chinese_armchair", (85, 79, 159), "N"), "cn_cabinet": ("chinese_cabinet", (126, 55, 287), "N"),
    "cn_console": ("chinese_console_table", (172, 34, 66), "N"), "cn_stool": ("chinese_stool", (60, 51, 63), "N"),
    "cn_tea_table": ("chinese_tea_table", (84, 84, 50), "N"), "round_coffee_table": ("coffee_table_round_01", (130, 130, 49), "N"),
    "desk_lamp": ("desk_lamp_arm_01", (20, 61, 89), "S"), "chair_padded": ("dining_chair_02", (43, 58, 97), "N"),
    "drawer_cabinet": ("drawer_cabinet", (114, 49, 188), "N"), "folding_stool": ("folding_wooden_stool", (53, 55, 44), "N"),
    "frame_tall": ("hanging_picture_frame_01", (59, 2, 84), "N"), "frame_wide": ("hanging_picture_frame_02", (75, 3, 50), "N"),
    "frame_oval": ("hanging_picture_frame_03", (39, 4, 50), "N"), "office_desk": ("metal_office_desk", (200, 95, 79), "N"),
    "lounge_chair": ("mid_century_lounge_chair", (101, 119, 117), "N"), "modern_armchair": ("modern_arm_chair_01", (82, 99, 102), "N"),
    "low_table": ("modern_coffee_table_01", (60, 120, 39), "N"), "tube_light": ("mounted_fluorescent_lights", (92, 65, 4), "N"),
    "mirror": ("ornate_mirror_01", (49, 3, 74), "N"), "painted_cabinet": ("painted_wooden_cabinet", (119, 61, 118), "N"),
    "painted_chair": ("painted_wooden_chair_01", (43, 54, 96), "N"), "crate": ("plastic_crate_01", (30, 41, 26), "N"),
    "monobloc": ("plastic_monobloc_chair_01", (64, 63, 88), "N"), "plant_tall": ("potted_plant_01", (59, 63, 134), "N"),
    "plant_pot": ("potted_plant_02", (70, 65, 84), "N"), "plant_small": ("potted_plant_04", (17, 18, 27), "N"),
    "side_table_ph": ("side_table_01", (55, 45, 55), "N"), "sofa_modern": ("sofa_02", (181, 82, 71), "N"),
    "chesterfield": ("sofa_03", (273, 93, 112), "N"), "photo_stand": ("standing_picture_frame_01", (10, 20, 25), "E"),
    "steel_shelves": ("steel_frame_shelves_01", (110, 50, 214), "N"), "tea_set": ("tea_set_01", (92, 48, 16), "N"),
    "small_tv": ("television_02", (40, 35, 41), "N"), "pillows": ("throw_pillows_01", (93, 46, 45), "N"),
    "vintage_cabinet": ("vintage_cabinet_01", (202, 67, 224), "N"), "old_kettle": ("vintage_electric_kettle", (32, 25, 30), "N"),
    "wall_clock": ("wall_clock", (32, 5, 32), "S"), "wheelchair": ("wheelchair_01", (82, 109, 110), "N"),
    "basket": ("wicker_basket_01", (38, 30, 12), "N"), "bookshelf_worn": ("wooden_bookshelf_worn", (137, 58, 206), "N"),
    "wet_floor": ("WetFloorSign_01", (30, 36, 63), "N"),
    "bowl": ("wooden_bowl_01", (31, 31, 9), "N"), "apple": ("food_apple_01", (10, 10, 9), "N"),
    "lime": ("food_lime_01", (6, 6, 8), "N"), "laptop": ("classic_laptop", (65, 49, 54), "N"),
    "med_box": ("medical_box", (53, 35, 10), "N"), "street_lamp": ("street_lamp_02", (39, 81, 168), "N"),
    "ph_bench": ("painted_wooden_bench", (116, 50, 89), "N"), "carton": ("cardboard_box_01", (39, 52, 34), "N"),
    "cassette": ("portable_cassette_player", (17, 4, 13), "N"),
    "utility_box": ("utility_box_01", (52, 43, 112), "N"),
}.items()})
_YAW = {"N": 0, "W": 90, "S": 180, "E": 270}   # yaw that turns a north-facing model to face this way
_STYLE = {}  # the current place's model swaps (places.PLACES[...]["models"]), set per area by _begin and story_parts


def _model(kind, fp, face, z0=0.0, grow=1.0, mat="wood"):
    """One part: the Fab model of `kind` facing `face`, centred in fp at its own size, shrunk to fit fp (or grown up
    to `grow` times to fill it). chapter_kit builds it from the shape "path@yaw"."""
    path, (w, d, h), front = MODELS[_STYLE.get(kind, kind)]
    yaw = (_YAW[face] - _YAW[front]) % 360
    if yaw % 180:
        w, d = d, w
    s = min(grow, (fp[2] - fp[0]) / w, (fp[3] - fp[1]) / d)
    return _slab(_sq(*_c(fp), w * s, d * s), z0, z0 + h * s, mat, f"{path}@{yaw:g}")


def _stretch(kind, fp, face, z0, z1, tint=""):
    """One part: the Fab / Poly Haven model of `kind` facing `face`, stretched to fill fp from z0 to z1."""
    path, _, front = MODELS[_STYLE.get(kind, kind)]
    return _slab(fp, z0, z1, tint or "wood", f"{path}@{(_YAW[face] - _YAW[front]) % 360:g}!" + (f"#{tint}" if tint else ""))


def _put_high(D, base, parts, side=None):
    """_put for wall-hung and ceiling things: inside the area, clear of every prop and thing at the same height (so
    they may hang above furniture), and off doorways and windows on their wall."""
    A, ch = D.area, D.ch
    boxes = [(p["lo"], p["hi"]) for p in ch.props.values()] + [
        ((t["at"][0] - t["size"][0] / 2, t["at"][1] - t["size"][1] / 2, t["at"][2]),
         (t["at"][0] + t["size"][0] / 2, t["at"][1] + t["size"][1] / 2, t["at"][2] + t["size"][2])) for t in ch.things.values() if t.get("size")]
    holes = [(o["side"], o["a"], o["b"], 0, o["top"]) for o in A.openings] + [
        (w["side"], w["a"], w["b"], w["z0"], w["z1"]) for w in ch.windows if w["room"] == A.name]
    for lo, hi, _, _ in parts:
        if lo[0] < A.x0 or lo[1] < A.y0 or hi[0] > A.x1 or hi[1] > A.y1:
            break
        if any(all(min(a[i], b[i]) < hi[i] and lo[i] < max(a[i], b[i]) for i in range(3)) for a, b in boxes):
            break
        u0, u1 = (lo[0], hi[0]) if side in ("N", "S") else (lo[1], hi[1])
        if any(s == side and a - 10 < u1 and u0 < b + 10 and z0 < hi[2] and lo[2] < z1 for s, a, b, z0, z1 in holes):
            break
    else:
        for lo, hi, mat, shape in parts:
            ch.prop(D._name(base), lo, hi, mat, shape)
        D.count += 1
        return True
    D.skipped += 1
    return False


def _noticeboard(fp, side, z, h):
    """A cork board in an aluminium frame on wall `side`, notices pinned up at odd angles of care."""
    return [_fit("noticeboard", _strip(fp, side, 3), side, z, z + h)]


def signature(ch, area, high):
    """The place's own things (places.PLACES[...]["signature"]): (kind, at, t, z, size). kind is a MODELS key, or a
    material for a plain slab of size (w, d, h). at is a wall as you come in (entry, back, left, right), "middle" or
    "ceiling"; t is how far along the wall (0-1), z the height it starts at; a model's size is its scale. Floor things
    go in before the set dresser (high=False), wall-hung and ceiling things after it (high=True)."""
    look = _place(ch, area)
    if not look.get("signature"):
        return
    D = _begin(ch, area, "signature", 0, {})
    A = D.area
    entry, back, left, right = _sides(A, {})
    walls = {"entry": entry, "back": back, "left": left, "right": right}
    for item in look["signature"]:
        kind, at, t, z, size = (tuple(item) + (0.5, 0, None))[:5] if len(item) == 2 else (tuple(item) + (None,) * 3)[:5]
        t, z = (0.5 if t is None else t), (z or 0)
        if (z >= HIGH or at == "ceiling") != high:
            continue
        if kind in MODELS:
            _, (w, d, h), _ = MODELS[_STYLE.get(kind, kind)]
            k = size or 1.0
            w, d, h = w * k, d * k, h * k
        else:
            w, d, h = size or (24, 3, 36)  # a cross
        side = walls.get(at)
        if side:
            fp, face = _fp(A, side, t * (_len(A, side) - w), w, d, 1), OPP[side]
        else:
            u = t if at == "ceiling" else 0.5  # a ceiling thing sits t along the room, off the ceiling light in the middle
            cx, cy = (A.x0 + u * A.w, A.y0 + A.d / 2) if back in "NS" else (A.x0 + A.w / 2, A.y0 + u * A.d)
            fp, face = _sq(cx, cy, *(_sz(back, w, d))), OPP[back]
            z = A.h - h if at == "ceiling" else z
        if kind == "ceiling_fan":  # it turns (chapter_kit.fan): a motion, not a fixed model
            D.motion("Fan", "fan", (*_c(fp), A.h - 35), size=(146 * (size or 1.0), 14, 2), phase=t)
            continue
        if kind == "cross":
            parts = [_fit("cross", fp, side, z, z + h)]
        elif kind == "stool":                # a red plastic stool, the kind under every HDB sink
            parts = _stool(*_c(fp), r=w / 2, h=h, mat="red")
        elif kind == "rack":
            parts = _rack(fp, side, z, h)
        elif kind == "noticeboard":
            parts = _noticeboard(fp, side, z, h)
        elif kind == "info_screen":          # a wall-hung display in a slim bezel (the screen material shows its UI)
            parts = [_fit("info_screen", _strip(fp, side, 4), side, z, z + h, Screen="screen")]
        elif kind == "paper":                # a sheet taped to the wall
            parts = [_slab(_strip(fp, side, 0.3), z, z + h, kind)]
        else:
            parts = [_model(kind, fp, face, z, grow=size or 1.0) if kind in MODELS else _slab(fp, z, z + h, kind)]
        base = "Sig" + kind.title().replace("_", "")
        if (_put_high(D, base, parts, side) if high else _put(D, base, parts)) and kind in ("info_screen", "rack") and side:
            # a screen's pages turn, a rack's status lights blink: the glow each throws dips now and then
            k, kel, inten, rad, rate, lz = (25, 7000, 1.2, 260, 2, z + h / 2) if kind == "info_screen" else (d / 2 + 15, 9000, 0.4, 130, 6, z + h * 0.6)
            dx, dy = {"N": (0, -k), "S": (0, k), "E": (-k, 0), "W": (k, 0)}[side]
            x, y = _c(fp)
            glow = D.lamp("ScreenGlow", (x + dx, y + dy, lz), kel, inten, rad)
            D.motion("ScreenPage", "flicker", (x + dx, y + dy, lz + 5), light=glow, rate=rate, sound="")
    _STYLE.clear()


def _dining(x, y, side, w=180, d=90, per=3, mat="wood"):
    """A dining table long along wall `side`, with `per` chairs down each long side."""
    parts = [_model("table", _sq(x, y, *_sz(side, w, d)), "N" if side in "NS" else "W", grow=1.2, mat=mat)]
    for k in range(per):
        u = (k - (per - 1) / 2) * (w / per)
        for sgn in (-1, 1):
            cx, cy = (x + u, y + sgn * (d / 2 + 18)) if side in "NS" else (x + sgn * (d / 2 + 18), y + u)
            parts.append(_model("chair", _sq(cx, cy, 60, 60), ("N" if sgn < 0 else "S") if side in "NS" else ("E" if sgn < 0 else "W"), mat=mat))
    return parts


def _deep(fp, side, d):
    """fp made d deep across the wall on `side`, about its own middle."""
    x0, y0, x1, y1 = fp
    if side in "NS":
        return (x0, (y0 + y1 - d) / 2, x1, (y0 + y1 + d) / 2)
    return ((x0 + x1 - d) / 2, y0, (x0 + x1 + d) / 2, y1)


def _stand_fan(x, y, side):
    """A pedestal fan at (x, y), its back to wall `side`."""
    return [_fit("stand_fan", _sq(x, y, *_sz(side, 45, 40)), side, 0, 115)]


def _toward(x, y, face, w, d):
    """A footprint w wide whose back edge is centred on (x, y) and which reaches d toward `face`."""
    return {"N": (x - w / 2, y, x + w / 2, y + d), "S": (x - w / 2, y - d, x + w / 2, y),
            "E": (x, y - w / 2, x + d, y + w / 2), "W": (x - d, y - w / 2, x, y + w / 2)}[face]


def _ahead(x, y, face, k):
    """(x, y) moved k toward `face`."""
    dx, dy = {"N": (0, k), "S": (0, -k), "E": (k, 0), "W": (-k, 0)}[face]
    return x + dx, y + dy


def _street_lamp(x, y, road):
    """An LED street lamp, its pole at (x, y) and its arm out over the road; returns (parts, the head's x, y)."""
    return [_fit("street_lamp", _toward(x, y, road, 60, 160), OPP[road], 0, 900)], _ahead(x, y, road, 140)


def _tiles(fp, side, z0, z1, kind, module, **slots):
    """A run of modules of `kind` side by side along fp, about `module` cm each, each stretched to its share."""
    n = max(1, round(_along(fp, side) / module))
    return [_fit(kind, _seg(fp, side, k / n, (k + 1) / n), side, z0, z1, **slots) for k in range(n)]


# ---------------- a chapter's own props (chapter_kit._Builder.prop) ----------------
# The story's props are boxes named for what they are. These put a model in exactly the same box, so nothing the
# chapter placed round them moves; a seat's model keeps its seat at the box's top.
def _back(ch, fp):
    """The wall a story prop backs on: the nearest wall of the room (or ground) round it, along its long sides (any
    side when it is near square). Outside every room, its south or west edge."""
    x0, y0, x1, y1 = fp
    w, d = x1 - x0, y1 - y0
    sides = "SNWE" if max(w, d) < 1.3 * min(w, d) else ("SN" if w > d else "WE")
    for r in list(ch.rooms.values()) + list(ch.grounds.values()):
        if r["x0"] <= (x0 + x1) / 2 <= r["x1"] and r["y0"] <= (y0 + y1) / 2 <= r["y1"]:
            gap = {"S": y0 - r["y0"], "N": r["y1"] - y1, "W": x0 - r["x0"], "E": r["x1"] - x1}
            return min(sides, key=gap.get)
    return sides[0]


def _screen(fp, side, z0, z1, mat):
    """A flat screen, its face (mat) away from wall `side`: a monitor on its foot when it stands on something (below
    100 cm), otherwise wall-hung in a slim bezel."""
    return [_fit("info_screen" if z0 >= 100 else "monitor", fp, side, z0, z1, Screen=mat)]


def _seats(fp, h, mat):
    """Rows filling fp, the seats at h: beam seating along the long way, a row every 61 cm across."""
    side = _long(fp)
    rows = max(1, round(_depth(fp, side) / 61))
    return [p for r in range(rows) for p in _tiles(_slice(fp, side, r * _depth(fp, side) / rows, (r + 1) * _depth(fp, side) / rows),
                                                   side, 0, h * 85 / 44, "beam_seats", 177, Seat=mat)]


def _chairs(fp, h, mat):
    """Rows of plastic chairs filling fp, about 50 cm a seat each way, all facing the long side's front."""
    x0, y0, x1, y1 = fp
    nx, ny = max(1, round((x1 - x0) / 50)), max(1, round((y1 - y0) / 50))
    sx, sy, face = (x1 - x0) / nx, (y1 - y0) / ny, OPP[_long(fp)]
    return [p for i in range(nx) for j in range(ny) for p in _chair(x0 + (i + 0.5) * sx, y0 + (j + 0.5) * sy, face, mat)]


def story_parts(ch, name, p):
    """The parts (lo, hi, mat, shape) of a chapter's own prop, by the word in its name, or None to keep it one box:
    dressing (named Area_Base3) is built already, models stay models, and a prop a beat shows or hides stays one
    actor, because hiding an actor does not hide the ones attached to it. The part in the prop's material comes first
    and takes its name."""
    lo, hi, mat, shape = p["lo"], p["hi"], p["mat"], p["shape"]
    shown = {n for b in ch.beats for n in b.get("show", []) + b.get("hide", [])} | {
        n for b in ch.beats for l in b.get("lines", []) if isinstance(l, dict) for n in l.get("show", []) + l.get("hide", [])}
    if "_" in name or shape.startswith("/") or name in shown:
        return None
    fp, z0, h = (lo[0], lo[1], hi[0], hi[1]), lo[2], hi[2]
    w, d, side = fp[2] - fp[0], fp[3] - fp[1], _back(ch, fp)
    _STYLE.clear()
    _STYLE.update(look_at(ch, lo, hi).get("models", {}))
    has = lambda *ks: any(k in name for k in ks)
    if has("Screen", "Monitor"):
        parts = _screen(fp, side, z0, h, mat)
    elif has("FruitBowl"):
        parts = _fruit_bowl(fp, z0)
    elif has("Radio"):
        parts = [_model("boombox", fp, OPP[side], z0, grow=1.2, mat=mat)]
    elif has("Laptop"):
        parts = [_fit("laptop", _sq(*_c(fp), *_sz(side, 32, 25)), side, z0, z0 + 22, Screen="screen")]  # 14", open, lit; its own size whatever the box
    elif has("Drone"):
        parts = [_model("drone", fp, OPP[side], z0, grow=2.0, mat=mat)]
    elif has("Canopy"):                      # a wake marquee: poles from the floor, a white roof, a striped valance
        parts = [_fit("marquee", fp, _long(fp), 0, h, Roof=mat)]
    elif has("Mug"):
        parts = [_slab(fp, z0, hi[2], mat, f"{FAB_MUG}@{_YAW[OPP[side]]}")]
    elif has("ExitSign"):
        parts = [_lay("exit_sign", fp, side, z0, h)]
    elif has("DoorLamp"):                    # the lamp over a door, lit in its colour
        parts = [_lay("pilot_lamp", fp, side, z0, h, Lens=mat)]
    elif has("FarewellCard"):
        parts = [_lay("card_standing", fp, side, z0, h)]
    elif has("Tin"):
        parts = [_lay("biscuit_tin", fp, side, z0, h, Tin=mat)]
    elif has("Folder", "File") and h - z0 <= 5:
        parts = [_lay("folder", fp, side, z0, h)]
    elif z0 > 0:
        return None
    elif has("Pillar"):
        parts = [_fit("column", fp, side, 0, h, Body=mat)]
    elif has("BoothDivider"):
        parts = [_lay("screen_divider", fp, side, 0, h, Fabric=mat)]
    elif has("DoorFrame"):
        parts = [_lay("door_frame", fp, side, 0, h)]
    elif has("KerbStone"):
        parts = _tiles(fp, "S" if w >= d else "W", 0, h, "kerb", 100, Stone=mat)
    elif has("Escalator"):                   # boarding end out from the platform, up through the ceiling
        parts = [_model("escalator", fp, "W" if w >= d else "N", grow=1.05, mat=mat)]
    elif has("Coffin"):
        parts = [_model("coffin", fp, "N" if d >= w else "E", grow=1.2, mat=mat)]
    elif has("Cradle"):
        parts = [_model("cradle", fp, OPP[side], grow=1.2, mat=mat)]
    elif has("Burner"):                      # a joss-paper burner (tools/blender/burner.py)
        parts = [_slab(fp, 0, h, mat, f"{_CM}/lsw_burner/")]
    elif has("Stage"):                       # a getai stage: plank deck, a pleated red skirt, footlights along the front
        parts = [_fit("stage", fp, side, 0, h, Skirt=mat)]
    elif has("Console"):                     # a control desk, its touch screen let into the top
        parts = [_fit("console", fp, side, 0, h, Body=mat)]
    elif has("Rail") and h <= 130:
        parts = _tiles(fp, side, 0, h, "rail", 150, Metal=mat)
    elif has("NicheWall"):
        parts = _tiles(fp, side, 0, h, "niche_wall", 196)
    elif has("Gate"):
        parts = _tiles(fp, side, 0, h, "gate", 100, Metal=mat)
    elif has("Letterboxes"):
        parts = _tiles(fp, side, 0, h, "letterboxes", 120)
    elif has("Rack", "Backups"):
        parts = _rack(fp, side, 0, h)
    elif has("TicketMachine", "HelpPoint", "Dock", "Dispenser"):
        parts = [_fit("kiosk", fp, side, 0, h, Screen="screen")]
    elif has("Door") and min(w, d) <= 12:
        parts = [_fit("door", _deep(fp, side, 18), side, 0, h, Leaf=mat)]   # the leaf lands on the old box; levers stand proud
    elif has("Stairs"):
        parts = _stairs(ch, fp, h, mat)
    elif has("WashingMachine"):
        parts = _washer(fp, side)
    elif has("Stretcher"):
        parts = [_fit("stretcher", fp, _long(fp), 0, h)]
    elif has("FoodStall"):
        parts = [_fit("stall_shell", fp, side, 0, h, Tile="w_tiled")]   # real wall tiles (flat white read as a blank board)
    elif has("Trolley"):
        parts = [_fit("trolley", fp, _long(fp), 0, h, Frame=mat)]
    elif has("Stool"):
        parts = [_model("folding_stool", _sq(*_c(fp), 56, 56), OPP[side], mat=mat)] if mat == "wood" else _stool(*_c(fp), r=min(w, d) / 2, h=h, mat=mat)
    elif has("Sink"):                        # a run of sink units, a steel bowl let in every metre
        n = max(1, round(_along(fp, side) / 100))
        parts = [q for k in range(n) for q in _counter(_seg(fp, side, k / n, (k + 1) / n), side, h, mat, sink=True)]
    elif has("Crate"):
        parts = [_model("crate", _sq(*_c(fp), 45, 45), OPP[side], k * MODELS["crate"][1][2], mat=mat) for k in range(max(1, round(h / 26)))]
    elif has("Cupboard"):
        parts = [_fit("wardrobe", fp, side, 0, h, Body=mat)] if h >= 150 else _cabinet(fp, side, h, mat, 2)
    elif has("Dash") and h <= 100:          # a cab dashboard under the windscreen
        parts = [_fit("console", fp, side, 0, h, Body=mat)]
    elif has("Drawer"):                      # a chest of drawers
        parts = [_fit("chest", fp, side, 0, h, Body=mat)]
    elif has("Shelf") and h <= 120:          # an open shelf unit, things on it
        top = _strip(fp, side, _depth(fp, side) - 6)
        parts = _cabinet(fp, side, h, mat, 0) + [
            _slab(_piece(top, side, 0.14, 0.14 * _along(fp, side), 20), h, h + 24, "red", f"{_CM}/lsw_book_row/@{_YAW[OPP[side]]}!"),
            _model("photo_stand", _piece(top, side, 0.34, 20, 20), OPP[side], h, mat="wood"),
            _model("plant_small", _piece(top, side, 0.6, 24, 24), OPP[side], h, grow=1.2, mat="green"),
            _slab(_piece(top, side, 0.85, 0.12 * _along(fp, side), 24), h, h + 16, "cardboard", f"{_CM}/lsw_box_row/@{_YAW[OPP[side]]}!")]
    elif has("Lift"):                        # lift doors in the wall, the floor indicator over them and a call button
        out = OPP[side] if _depth(fp, OPP[side]) <= 14 else side
        parts = [_fit("lift_doors", fp, OPP[out], 0, h + 22)]
    elif has("Port"):                        # a charging post: a slim pillar with a lit band
        parts = [_fit("bollard", fp, side, 0, h, Band="led")]
    elif has("Workbench"):
        parts = [_fit("lab_bench", fp, side, 0, h, Body=mat)]
    elif has("Desk") and h < 95:
        parts = _desk(fp, side, h, mat)
    elif has("Desk", "Table"):
        parts = _counter(fp, side, h, mat) if h >= 95 else _table(*_c(fp), w, d, h, mat, shape, mat if mat in ("wood", "oak") else "metal")
    elif has("Counter"):
        parts = [_fit("reception", fp, side, 0, h, Body=mat)] if h >= 100 else _counter(fp, side, h, mat)
    elif has("Bed") and not has("Bedside"):
        parts = [_model("bed" if max(w, d) >= 180 else "sofa", fp, OPP[side], grow=1.2, mat=mat)]  # a short one is a daybed
    elif has("Piano") and h >= 95:           # an upright (tools/blender/piano.py), no taller than the box
        parts = [_model("piano_up", fp, OPP[side], grow=min(1.2, h / MODELS["piano_up"][1][2]), mat=mat)]
    elif has("Piano"):                       # a low one: a digital piano
        parts = [_fit("digital_piano", fp, side, 0, h, Body=mat)]
    elif has("Fridge"):
        parts = [_fit("fridge", fp, side, 0, h, Body=mat)]
    elif has("Seats", "Row"):
        parts = _seats(fp, h, mat)
    elif has("Chairs"):
        parts = _chairs(fp, h, mat)
    elif has("Sofa", "Armchair") or (has("Chair") and min(w, d) >= 70):
        parts = [_model("sofa_modern" if max(w, d) >= 180 else "sofa" if max(w, d) >= 126 else "armchair", fp, OPP[side], mat=mat)]   # a 2.7 m one was a 1.26 m loveseat: Julian sat half off it (Ch21)
    elif has("Chair"):
        parts = [_model("chair", fp, _sit_facing(ch, name, *_c(fp), OPP[side]), grow=1.1, mat=mat)]
    elif has("Bench"):
        parts = _bench(fp, side, h, mat)
    else:
        return None
    return sorted(parts, key=lambda q: q[2] != mat)


def _rack(fp, side, z, h):
    """A row of server racks, 60 cm each, their perforated doors facing out."""
    return _tiles(fp, side, z, z + h, "server_rack", 60)


def _stairs(ch, fp, h, mat):
    """A timber stair (tools/blender/stairs.py: treads, painted risers and spandrels, balustrade) up the long way,
    rising toward the end nearer a wall; h is the rise, the handrail stands 1 m over it."""
    x0, y0, x1, y1 = fp
    along_y = (y1 - y0) >= (x1 - x0)
    room = next((r for r in list(ch.rooms.values()) + list(ch.grounds.values())
                 if r["x0"] <= (x0 + x1) / 2 <= r["x1"] and r["y0"] <= (y0 + y1) / 2 <= r["y1"]), None)
    up = ("N" if not room or room["y1"] - y1 <= y0 - room["y0"] else "S") if along_y else ("E" if not room or room["x1"] - x1 <= x0 - room["x0"] else "W")
    return [_fit("stairs", fp, up, 0, h * 2.4 / 1.4, Tread=mat, Paint="white", Rail=mat)]   # the model: 1.4 rise, 2.4 to the rail


def _fruit_bowl(fp, z0):
    """A wooden bowl filling fp, three apples and two limes in it."""
    x, y = _c(fp)
    r = min(fp[2] - fp[0], fp[3] - fp[1])
    fruit = [("apple", -0.2, -0.12), ("apple", 0.18, -0.14), ("apple", 0.0, 0.18), ("lime", -0.22, 0.14), ("lime", 0.2, 0.16)]
    return [_model("bowl", _sq(x, y, r, r), "N", z0, grow=2.0, mat="wood")] + [
        _model(k, _sq(x + u * r, y + v * r, 12, 12), "N", z0 + r * 0.08 + (3 if k == "lime" else 0), grow=1.0, mat="red") for k, u, v in fruit]


def _sit_facing(ch, name, x, y, otherwise):
    """The way a seat at (x, y) faces: the nearest edge of a table or desk within 4 m, else the nearest seat, else
    `otherwise` (seats round one table face it, not each other)."""
    def near(keys, edge):
        return min([(math.hypot(px - x, py - y), px, py) for n, q in ch.props.items() if n != name and any(k in n for k in keys)
                    for px, py in [(min(max(x, q["lo"][0]), q["hi"][0]), min(max(y, q["lo"][1]), q["hi"][1])) if edge else
                                   ((q["lo"][0] + q["hi"][0]) / 2, (q["lo"][1] + q["hi"][1]) / 2)]
                    if (px, py) != (x, y)], default=None)
    near = near(("Table", "Desk"), True) or near(("Chair", "Sofa"), False)
    near = near if near and near[0] < 400 else None
    return _face(near[1] - x, near[2] - y) if near and near[0] < 400 else otherwise


_MARKERS = ("Wrist", "Chest", "Irene", "Patient", "Stand", "Tree")  # a hand on someone, getting up, a tree: nothing to see


@functools.lru_cache(None)
def _lsw_wd(kind):
    """lsw_<kind>'s footprint (W, D) in cm from its glTF (y up), or None before it is built."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "blender", "models", f"lsw_{kind}", f"lsw_{kind}.gltf")
    try:
        with open(p) as f:
            acc = [a for a in json.load(f)["accessors"] if a.get("type") == "VEC3" and "min" in a]
    except OSError:
        return None
    ext = lambda i: (max(a["max"][i] for a in acc) - min(a["min"][i] for a in acc)) * 100
    return ext(0), ext(2)


def _lay(kind, fp, side, z0, z1, **slots):
    """_fit, turned a quarter if need be so the model's long side lies along fp's (a phone or a pen on a desk)."""
    wd = _lsw_wd(kind)
    if wd and (wd[0] >= wd[1]) != ((side in "NS") == (fp[2] - fp[0] >= fp[3] - fp[1])):
        side = TURN[side]
    return _fit(kind, fp, side, z0, z1, **slots)


# A story thing's word -> the model laid into its box (tools/blender: smalls, homegoods, workplace, life, ...), with
# slot tints; "" keeps nothing of its own (the prop under it is the thing: a piano's keys, a burner's side).
_THINGS = (
    (("Keys", "PianoKeys", "BurnerSide", "Ticket", "Letterbox", "TentPole", "FrontDoor"), ""), (("Phone",), "phone"), (("SmallShoes",), "kid_shoes"), (("Shoes",), "shoes"),
    (("Headphones",), "headphones"), (("Badge", "AegisCard", "VisitorPass", "Lanyard"), "badge"), (("TeaUrn",), "tea_urn"),
    (("Bell",), "desk_bell"), (("Tin",), "biscuit_tin", "Tin"), (("Folder", "Binder"), "folder"), (("Clicker",), "clicker"),
    (("Reader", "KeyServer"), "card_reader"), (("Switch",), "switch"), (("Pen", "Pencil"), "pen"), (("Glove",), "glove"), (("Boots",), "boots"),
    (("Cardigan",), "cardigan"), (("Rosary",), "rosary"), (("PeanutCups",), "peanut_cups"), (("Curtain",), "curtain"),
    (("Apron",), "apron"), (("Uniform",), "shirt_hung"), (("Blanket", "Blankets"), "blanket_folded"), (("Photo",), "photo_frame"),
    (("FarewellCard", "NameCard"), "card_standing"), (("Fridge",), "fridge", "Body"), (("RiceCooker",), "rice_cooker"),
    (("DishRack",), "dish_rack"), (("CouponSign",), "coupon_sign"), (("OldBicycle",), "bicycle"), (("Notice",), "info_board"),
    (("Kiosk",), "kiosk"), (("Whiteboard",), "whiteboard"), (("Rail",), "handrail"), (("Kerb",), "kerb", "Stone"),
    (("Out",), "exit_sign"), (("Recycling",), "pedal_bin"), (("LeafletRack", "Leaflets"), "pamphlet_rack"),
    (("Key",), "keys"), (("TehTarik",), "tea_glass"), (("Tray",), "tray"),
)


def thing_parts(ch, name, t):
    """The parts (lo, hi, mat, shape) an Interactable looks like, by the word in its name (chapter_kit.look): a model at
    its own size or parts in its box, [] for nothing, None to keep its own box. A seat no higher than a cushion sits on
    a prop that is the seat already."""
    (x, y, z), (w, d, h), mat = t["at"], t["size"], t["mat"]
    fp, z0 = _sq(x, y, w, d), z - h / 2
    # its box centred on `at` can reach below the surface it stands on (at given as its foot): it stands on it instead
    # (Ch07's photo frame was 9 cm into the desk, the mugs 5 cm into their tables)
    z0 = max([z0] + [q["hi"][2] for q in ch.props.values() if q["lo"][0] <= x <= q["hi"][0] and q["lo"][1] <= y <= q["hi"][1]
                     and z0 < q["hi"][2] <= z and not q.get("hidden")])
    has = lambda *ks: any(k in name for k in ks)
    if re.search(r"Look\d*$", name) or name.startswith("Columbarium_"):   # a set's look over its piece (sets_b._put, a niche)
        return []
    if str(t.get("shape", "")).startswith("/"):  # a set's look made as a model (sets_a._look shape=): it fills its box
        return [((fp[0], fp[1], z0), (fp[2], fp[3], z0 + h), mat, t["shape"])]
    key = re.sub(r"\d+$", "", name.rsplit("_", 1)[-1])       # a set's look is Area_Word<n>
    under = any(q["lo"][0] - 30 <= x <= q["hi"][0] + 30 and q["lo"][1] - 30 <= y <= q["hi"][1] + 30 and q["hi"][2] <= z for q in ch.props.values())
    if has(*_MARKERS) or (has("Bench", "Seat", "Chair") and h < 30 and under and not t.get("look")):
        return []
    _STYLE.clear()
    _STYLE.update(look_at(ch, (fp[0], fp[1], z0), (fp[2], fp[3], z0 + h)).get("models", {}))
    side = _back(ch, fp)
    own = lambda kind: _sq(x, y, *[max(MODELS[_STYLE.get(kind, kind)][1][:2])] * 2)  # a square it fits at its own size
    if t.get("look"):
        kind, face, *tint = t["look"]                # a third word recolours the model (chapter_kit.mesh "#mat")
        lo, hi, m, shape = _model(kind, own(kind), face, 0.0, mat=mat)
        return [(lo, hi, m, shape + "".join("#" + c for c in tint))]
    if has("Calendar"):                      # the tear-off calendar on the wall (tools/blender/calendar.py)
        return [_model("calendar", own("calendar"), OPP[side], z0, mat=mat)]
    if has("Drone"):                         # a care drone hovering (tools/blender/drone.py)
        return [_model("drone", fp, "N", z0, grow=2.0, mat=mat)]
    if has("PianoBench"):
        return _bench(fp, side, h, mat)
    if has("Bench"):                         # a painted wooden bench, its back to the wall
        return [_model("ph_bench", own("ph_bench"), OPP[side], z0, mat=mat)]
    if has("Lamp") and h >= 150:             # a lamp post to run to
        return [_model("street_lamp", own("street_lamp"), OPP[side], z0, mat=mat)]
    if has("DrugBag"):
        return [_model("med_box", fp, OPP[side], z0, grow=1.0, mat=mat)]
    if has("Bag"):                           # a work bag (tools/blender/tote.py)
        return [_model("tote", own("tote"), OPP[side], z0, mat=mat)]
    if has("Seat", "Chair"):                 # a cushion with no seat under it is a plastic chair on the floor
        kind = "monobloc" if h < 30 else "chair_padded" if mat == "fabric" else "chair"
        return [_model(kind, own(kind), _sit_facing(ch, name, x, y, OPP[side]), 0.0 if h < 30 else z0, mat=mat)]
    if has("Kettle"):
        return [_model("old_kettle", own("old_kettle"), OPP[side], z0, mat=mat)]
    if has("Crates"):                        # two stacks of two
        halves = [(fp[0], fp[1], x, fp[3]), (x, fp[1], fp[2], fp[3])] if w >= d else [(fp[0], fp[1], fp[2], y), (fp[0], y, fp[2], fp[3])]
        return [_model("crate", hf, OPP[side], z0 + k * MODELS["crate"][1][2], mat=mat) for hf in halves for k in (0, 1)]
    if mat == "paper" and h <= 1:            # a sheet lying flat stays a sheet
        return None
    if key.startswith("Lamp") and h < 30:    # a panel's pilot lamp in its colour
        return [_lay("pilot_lamp", fp, side, z0, z0 + h, Lens=mat)]
    if has("Laptop"):                        # a 14-inch laptop open on what it stands on, its screen lit (the Poly Haven one was a 90s brick at 65 cm)
        top = max((q["hi"][2] for q in ch.props.values() if q["lo"][0] - 30 <= x <= q["hi"][0] + 30 and
                   q["lo"][1] - 30 <= y <= q["hi"][1] + 30 and q["hi"][2] <= z), default=z0)
        return [_fit("laptop", _sq(x, y, *_sz(side, 32, 25)), side, top, top + 22, Screen="screen")]
    if has("Mug"):                           # one mug, or two side by side
        n = 2 if key.endswith("Mugs") else 1
        return [_slab(_seg(fp, side, k / n, (k + 1) / n), z0, z0 + h, mat, f"{FAB_MUG}@{_YAW[OPP[side]]}") for k in range(n)]
    if mat == "screen" and has("Kiosk") and h >= 100:   # a standing kiosk, its screen lit (it was a monitor stretched 1.8 m tall)
        return [_fit("kiosk", _sq(x, y, *_sz(side, 50, 40)), side, z0, z0 + 150, Screen="screen")]
    if mat == "screen":                      # a phone, a tablet lying flat, else a monitor standing
        kind = "phone" if max(w, d) <= 16 else "tablet" if h <= 3 else "monitor"
        desk = next((q for q in ch.props.values() if q["lo"][0] - 30 <= x <= q["hi"][0] + 30 and
                     q["lo"][1] - 30 <= y <= q["hi"][1] + 30 and q["hi"][2] <= z), None)
        if kind == "monitor" and desk:       # at a desk's edge: its back to the desk, its face to her at that edge
            cx, cy = (desk["lo"][0] + desk["hi"][0]) / 2 - x, (desk["lo"][1] + desk["hi"][1]) / 2 - y
            dx, dy = desk["hi"][0] - desk["lo"][0], desk["hi"][1] - desk["lo"][1]
            if abs(cx) / dx > abs(cy) / dy:
                side = ("E" if cx > 0 else "W") if abs(cx) > dx / 3 else side
            else:
                side = ("N" if cy > 0 else "S") if abs(cy) > dy / 3 else side
            top = desk["hi"][2]                # standing on the desk at a 24-inch monitor's size (its box was 4 cm deep, sunk in)
            return [_fit(kind, _sq(x, y, *_sz(side, max(w, d, 50), 18)), side, top, top + 42, Screen="screen")]
        return [_lay(kind, fp, side, z0, z0 + h, Screen="screen")]
    if has("CouponCar"):
        return [_model("sedan", fp, "N" if d >= w else "E", z0, mat=mat)]
    for words, kind, *slot in _THINGS:
        if any(key.endswith(k) for k in words):
            return [_lay(kind, fp, side, z0, z0 + h, **({slot[0]: mat} if slot else {}))] if kind else []
    return None


# ---------------- life ----------------
def _axis(side):
    return "x" if side in "NS" else "y"


def _fan(D, x, y, z, span=125, rate=200.0):
    return D.motion("Fan", "fan", (x, y, z), size=(span, 14, 2), mat="white", rate=rate)


def _tube(D, x, y, z, along="x", k=5000, i=4.0, r=700, flicker=False):
    """A ceiling batten (a fitting and its light); flicker=True for a tired one."""
    _put_high(D, "Tube", [_fit("batten", _sq(x, y, *((120, 8) if along == "x" else (8, 120))), "S" if along == "x" else "W", z, z + 6)])
    name = D.lamp("TubeLight", (x, y, z - 15), k, i, r)
    if flicker:
        D.motion("Flicker", "flicker", (x, y, z - 5), light=name, rate=30)
    return name


def _spot(D, x, y, r=25):
    return keep_clear(D.ch, D.area, (x - r, y - r, 0), (x + r, y + r, 1), 10)


def _band(A, side, inset, a=0.15, b=0.85):
    """Floor points `inset` off wall `side`, from fraction a to b along it."""
    L = _len(A, side)
    return [_c(_fp(A, side, L * f, 0, 0, inset)) for f in (a, b)]


def _walk(D, pts, body="manny", speed=120, pause=4.0):
    pts = [p for p in pts if _spot(D, *p)]
    return D.walker("Walker", pts, body=body, speed=speed, pause=pause) if len(pts) >= 2 else None


def _birds(D, pts, size=None):
    n = 0
    for x, y in pts:
        if _spot(D, x, y):
            D.motion("Bird", "bird", (x, y, 6), size=size, phase=D.rng.uniform(0, 5))
            n += 1
    return n


def _pass(D, kind, side, inset, z, sign=1, extra=1500.0, shift=0.0, **kw):
    """A vehicle passing along edge `side`, `inset` off it, from `extra` beyond one end to `extra` beyond
    the other (sign -1: the other way); a dwell stops it level with the middle of the edge."""
    A, L = D.area, _len(D.area, side)
    x, y = _c(_fp(A, side, 0, 0, 0, inset))
    ux, uy = (1, 0) if side in "NS" else (0, 1)
    s = (-extra if sign > 0 else L + extra) + shift
    yaw = (0 if side in "NS" else 90) + (0 if sign > 0 else 180)
    return D.motion(kind.title(), kind, (x + ux * s, y + uy * s, z), yaw=yaw,
                    offset=(ux * sign * (L + 2 * extra), uy * sign * (L + 2 * extra), 0), **kw)


def _lane_clear(D, side, inset, half=60):
    """Nothing of the story stands in this lane (a parked car, a bus at the stop): traffic may pass through.
    Ask before dressing the area, or its own kerbs and stains count against it."""
    L = _len(D.area, side)
    return all(_spot(D, *_c(_fp(D.area, side, t, 0, 0, inset)), r=half) for t in range(100, int(L) - 99, 100))


# ======================= homes (A1) =======================
def dress_hdb_living(ch, area, seed=0, **opts):
    """A1 HDB living room: TV console 1.8 x 0.4, sofa 2.0 x 0.9, altar cabinet <= 0.5 deep, shelter door,
    shoe cabinet 1.0 x 0.35 x 1.0 by the door, dining table 1.2 x 0.8, 1.25 m ceiling fan."""
    D = _begin(ch, area, "hdb_living", seed, opts)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    fp = _fp(A, back, None, 120, 45)
    shrine = _place(ch, area).get("shrine", "altar")
    if shrine == "catholic":
        _look(D, "Shrine", _dot(_strip(fp, OPP[back], 25), back, 0.5, 16), 90, 118,
              "A palm cross tucked behind the Sacred Heart. The candle under it hasn't been lit in a while.",
              mat="paper", dress=_cabinet(fp, back, 90, "wood", 2) + [_fit("votive", _dot(fp, back, 0.8, 8), back, 90, 104)])
    elif shrine == "altar" and _look(D, "Altar", fp, 0, 90, "Oranges going soft on the plate. Nobody has cleared the joss-stick ash.",
             mat="wood", dress=[_fit("altar_items", _strip(fp, back, 30), back, 90, 125)]):
        D.lamp("AltarLamp", (*_c(fp), 112), 1800, 0.6, 150)
    _look(D, "Certificate", _fp(A, left, _near(entry, 60), 30, 2), 125, 170,  # no calendar: the tear-off one is the game's only countdown
          "A school certificate in a frame. The name has faded in the afternoon sun.")
    _look(D, "ShelterDoor", _fp(A, back, -5, 90, 10), 0, 200,
          "The shelter door, heavy steel. Behind it, boxes nobody has opened since the move.", mat="metal")
    fp = _fp(A, left, None, 180, 40)                                    # TV console, a set-top box, the set above it
    if _put(D, "TVConsole", [_model("tv_stand", fp, OPP[left]), _model("tv", _seg(_strip(fp, left, 24), left, 0.17, 0.83), OPP[left], 45),
                             _fit("settop", _dot(_slice(fp, left, 18, 34), left, 0.3, 20), left, 45, 50)]):
        glow = D.lamp("TVGlow", (*_c(fp), 100), 7500, 1.5, 300)
        D.motion("TVFlicker", "flicker", (*_c(fp), 140), light=glow, rate=40, sound="amb_tv")
    fp = _fp(A, right, _near(entry, 35), 200, 90)
    _put(D, "Sofa", [_model("sofa", fp, OPP[right], grow=1.15, mat="fabric"), _fit("aircon", _seg(_strip(fp, right, 25), right, 0.25, 0.75), right, 215, 245)])
    _put(D, "ShoeCabinet", [_model("sideboard", _fp(A, entry, 2, 100, 35), OPP[entry])])
    _put(D, "Cabinet", _shelf(D, _fp(A, entry, -2, 80, 30), entry, 180, 4, "wood"))
    x, y = _c(_fp(A, right, _far(entry, 2), 200, 160))                  # dining set in the far corner
    _put(D, "Dining", _dining(x, y, right, 120, 80, 2))
    _put(D, "Clock", [_model("wall_clock", _fp(A, entry, 110, 32, 5), OPP[entry], 200)])
    x, y = _c(_fp(A, back, 300, 45, 40))                               # standing fan between the altar and the shelter
    _put(D, "StandFan", _stand_fan(x, y, back))
    fp = _fp(A, left, _far(entry, 5), 45, 45)
    _put(D, "Plant", [_model("plant", fp, OPP[left], grow=1.6)])
    _put(D, "Cat", [_fit("cat", _fp(A, left, _far(entry, 60), 45, 25, 5), left, 0, 22)])
    _fan(D, *A.centre(), A.h - 35)
    return _done(D)


def dress_hdb_kitchen(ch, area, seed=0, **opts):
    """A1 HDB kitchen: counter 0.6 deep x 0.88 high with sink and gas hob, wall cabinets, fridge at the end,
    washing machine and laundry at the back (the yard side), cool LED batten. Kitchen-pack crockery on the worktops."""
    D = _begin(ch, area, "hdb_kitchen", seed, opts, 40.0)
    A = D.area
    entry, back, run, other = _sides(A, opts)
    fp = _fp(A, run, _near(entry, 5), 70, 64)
    _look(D, "Fridge", _strip(fp, run, 64), 0, 175,
          "Magnets holding a clinic card, a takeaway menu, a drawing gone yellow.", mat="enamel")
    t, n, units = 5, 0, []
    for kind, w in (("Worktop", 60), ("Sink", 80), ("Worktop", 60), ("Hob", 70), ("Worktop", 60)):
        if t + w > _len(A, run) - 80:
            break
        fp = _fp(A, run, _far(entry, t), w, 60)
        # the sink unit has its worktop and bowl; the rest are carcasses under one worktop laid after over each run
        parts = _counter(fp, run, sink=True) + [_fit("tap", _piece(fp, run, 0.5, 6, 22, 2), run, 88, 120)] if kind == "Sink" else _carcass(fp, run)
        if kind == "Hob":                     # the hood over it to the ceiling's edge
            parts += [_fit("hood", _strip(fp, run, 50), run, 175, min(A.h, 250))]
        else:
            parts += _wall_unit(fp, run, 150, 215)
        if kind == "Hob":                     # a two-burner hob on the worktop, a pot and a pan on it
            parts += [_fit("hob", _slice(fp, run, 9, 51), run, 88, 94)]
            parts += [_slab(_dot(fp, run, 0.27, 26), 94, 116, "metal", FAB_POT), _slab(_dot(fp, run, 0.73, 34), 94, 101.5, "metal", FAB_PAN)]
        if kind == "Worktop":
            n += 1
            parts += ([_slab(_dot(fp, run, 0.3, 24), 88, 98, "white", FAB_BOWL), _slab(_dot(fp, run, 0.75, 11), 88, 99, "white", FAB_MUG)] if n == 1 else
                      [_slab(_dot(fp, run, 0.32, 24), 88, 114, "white", FAB_TEAPOT), _slab(_dot(fp, run, 0.76, 22), 88, 92, "white", FAB_PLATE),
                       _slab(_dot(fp, run, 0.76, 22), 89.5, 93.5, "white", FAB_PLATE)] if n == 2 else
                      [_slab(_slice(_seg(fp, run, 0.12, 0.88), run, 0, 6), 122, 130, "metal", facing(FAB_RACK, run)),
                       _slab(_dot(fp, run, 0.7, 7), 88, 102, "glass", FAB_GLASS)])
        units.append(fp if _put(D, kind, parts) and kind != "Sink" else None)
        t += w + GAP + 1
    group = []                                # one worktop over each run of units placed side by side, joints included:
    for fp in units + [None]:                 # it covers only cleared footprints and the 3 cm between them
        if fp:
            group.append(fp)
        elif group:
            box = (min(f[0] for f in group), min(f[1] for f in group), max(f[2] for f in group), max(f[3] for f in group))
            ch.prop(D._name("Worktop"), *_fit("worktop", box, run, 84, 88, Top="worktop"))
            group = []
    if _len(A, entry) >= 220:                                           # galley: a second run opposite
        fp = _fp(A, other, _far(entry, 5), 70, 60)
        _look(D, "RiceCooker", _dot(fp, other, 0.5, 30), 88, 114, "The rice cooker's light is on warm. The pot is half full.",
              mat="white", dress=_counter(fp, other))
        fp = _fp(A, other, _far(entry, 160), 70, 60)
        _look(D, "DishRack", _piece(fp, other, 0.5, 45, 30, 5), 88, 120, "Two cups upturned on the rack, one with a chipped rim.",
              mat="metal", dress=_counter(fp, other))
        _put(D, "Worktop", _counter(_fp(A, other, _far(entry, 82), 70, 60), other))
        _put(D, "Stool", _stool(*_c(_fp(A, other, _near(entry, 40), 34, 34)), r=16, h=45, mat="red"))
    if not any("wash" in n.lower() for n in (*ch.props, *ch.things)):  # the story's own washer wins
        _put(D, "Washer", _washer(_fp(A, back, None, 60, 60), back))
    _put(D, "PedalBin", [_fit("pedal_bin", _fp(A, other, _near(entry, 90), 28, 30), other, 0, 42)])
    x, y = _c(_fp(A, run, None, 0, 0, 90))
    _tube(D, x, y, A.h - 6, _axis(other), k=6000, i=4.0)
    win = next((w for w in ch.windows if w["room"] == A.name and w["side"] == back), None) or \
        next((w for w in ch.windows if w["room"] == A.name), None)
    if win:                                  # on a bamboo pole out of the window, as HDB laundry hangs
        ws, m = win["side"], (win["a"] + win["b"]) / 2
        out = {"N": A.y1 + 55, "S": A.y0 - 55, "E": A.x1 + 55, "W": A.x0 - 55}[ws]
        x, y = (m, out) if ws in "NS" else (out, m)
        pole = (_sq(x, y, 240, 12) if ws in "NS" else _sq(x, y, 12, 240))
        ch.prop(f"{A.name}_LaundryPole", *_fit("laundry_pole", pole, ws, win["z1"] + 2, win["z1"] + 14))  # outside: not _put
        wash = random.Random(f"{ch.map}:{A.name}:wash")   # a different wash each day (the same blue, white, red shirts hung
        n = wash.choice((3, 4))                          # in every kitchen); the flat itself stays as it was (D.rng)
        cols = wash.sample(("blue", "white", "red", "yellow", "green", "orange", "paper", "fabric"), n)
        for k, (dx, c) in enumerate(zip((-70, 0, 65) if n == 3 else (-88, -30, 28, 86), cols)):
            px, py = (x + dx, y) if ws in "NS" else (x, y + dx)
            towel = wash.random() < 0.3
            w, h = (40, 60) if towel else (50, 70)
            D.motion(f"{'Towel' if towel else 'Laundry'}{k}", "sway", (px, py, win["z1"] - 30), size=(w, 2, h) if ws in "NS" else (2, w, h),
                     mat=c, phase=k * 0.7)
    return _done(D)


def dress_hdb_bathroom(ch, area, seed=0, **opts):
    """A1 HDB bathroom (no bathtub): shower set with mixer, wash basin, pedestal WC, floor trap, a pail.
    The room size is an estimate (about 1.7 x 2.4)."""
    D = _begin(ch, area, "hdb_bathroom", seed, opts, 25.0)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    fp = _fp(A, left, _far(entry, 12), 50, 42)
    basin = [_fit("basin", fp, left, 0, 88), _fit("mirror_cabinet", _strip(fp, left, 12), left, 110, 170)]
    _look(D, "Toothbrushes", _dot(_strip(fp, left, 10), left, 0.2, 8), 88, 100,
          "Two toothbrushes in one cup. The paste squeezed from the middle.", mat="blue", dress=basin) or _put(D, "Basin", basin)
    _look(D, "RollHolder", _fp(A, right, _far(entry, 70), 14, 12), 65, 78,
          "The toilet roll is down to its last few sheets. A new one waits on the cistern.", mat="white")
    _put(D, "Pail", [_fit("pail", _fp(A, back, 45, 32, 32, 10), back, 0, 30, Plastic="red")])
    _put(D, "Shower", [_fit("shower_set", _fp(A, back, 80, 15, 12), back, 0, 205)])   # mixer, riser rail, head, hose, floor trap
    fp = _fp(A, right, _far(entry, 20), 40, 70)
    _put(D, "WC", [_model("toilet", fp, OPP[right])])
    _put(D, "Bidet", [_fit("tap", _fp(A, right, _far(entry, 2), 6, 12), right, 45, 62)])   # the bidet spray on its hook
    _put(D, "TowelRail", [_fit("towel_rail", _fp(A, left, _near(entry, 5), 50, 8), left, 148, 154)])
    _put(D, "Shelf", [_fit("bath_shelf", _fp(A, left, _far(entry, 90), 40, 12), left, 158, 180)])
    _put(D, "Vent", [_fit("vent", _fp(A, right, _near(entry, 20), 30, 3), right, A.h - 45, A.h - 15)])
    _put(D, "Squeegee", [_fit("squeegee", _fp(A, right, _near(entry, 60), 30, 8), right, 0, 110)])
    D.lamp("Light", (*A.centre(), A.h - 20), 5000, 3.0, 350)
    x, y = _c(_fp(A, left, _near(entry, 30), 0, 0, 6))
    D.motion("Towel", "sway", (x, y, 125), size=(2, 40, 50) if left in "WE" else (40, 2, 50), mat="fabric", rate=4)
    return _done(D)


def dress_hdb_bedroom(ch, area, seed=0, **opts):
    """A1 HDB bedroom (master about 3.2 x 3.6): bed, bedside table, wardrobe, dressing table, split air-con
    over the bed, ceiling fan, a laundry rack with a uniform drying."""
    D = _begin(ch, area, "hdb_bedroom", seed, opts, 30.0)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    fp = _fp(A, left, _far(entry, 5), 180, 60)                          # three doors, a suitcase on top, the sleeve at a gap
    _look(D, "Wardrobe", _strip(fp, left, 58), 0, 210, "The wardrobe door won't sit flush. A sleeve is caught in it.", mat="wood",
          dress=[_fit("suitcase", _inset(_strip(fp, left, 50), 4), left, 210, 238, Shell="blue"),
                 _fit("sleeve", _piece(fp, left, 0.5, 14, 3, 58), left, 62, 92, Cloth="red")])
    fp = _fp(A, left, _near(entry, 5), 100, 45)
    x, y = _c(_fp(A, left, _near(entry, 5), 100, 36, 47))
    _look(D, "AlarmClock", _dot(_strip(fp, left, 20), left, 0.7, 12), 75, 85, "The alarm clock is still set for six.", mat="dark",
          dress=_desk(fp, left, 75, "wood") + [_model("mirror", _seg(_strip(fp, left, 4), left, 0.2, 0.8), OPP[left], 95)] + _stool(x, y, r=18, mat="fabric"))
    fp = _fp(A, right, _near(entry, 40), 110, 45)
    _look(D, "Uniform", _seg(_strip(fp, right, 3), right, 0.15, 0.6), 95, 160,
          "A school uniform pegged on the rack, the collar still damp.", mat="white",
          dress=[_fit("clothes_rack", fp, right, 0, 165)])
    L = _len(A, back)
    for w, t in ((153, (L - 153) / 2), (107, L - 112), (107, 5)):        # a queen across the back wall, or a single in a corner
        fp = _fp(A, back, t, w, 200)                                     # plinth, frame, mattress, duvet, pillows, headboard, air-con
        pillows = [(0.08, 0.48), (0.52, 0.92)] if w > 130 else [(0.15, 0.85)]
        if _put(D, "Bed", [_stretch("bed", fp, OPP[back], 0, 75), _fit("aircon", _seg(_strip(fp, back, 25), back, 0.2, 0.8), back, 210, 240)]):
            break
    for tb in (t - 50, t + w + 5):                                       # a bedside table on a free side
        if _put(D, "Bedside", [_model("nightstand", _fp(A, back, tb, 45, 40), OPP[back])]):
            D.lamp("BedsideLamp", (*_c(_fp(A, back, tb, 45, 40)), 80), 2700, 1.2, 250)
            break
    fp = _fp(A, right, _near(entry, 60), 44, 44, 50)                   # a chair with the week's clothes on it
    _put(D, "ClothesChair", [_model("chair", fp, left), _fit("clothes_pile", _inset(_sq(*_c(fp), 40, 40), 4), left, 46, 58)])
    _put(D, "CeilingLight", [_fit("ceiling_light", _fp(A, back, None, 40, 40, 100), back, A.h - 6, A.h)])
    x, y = _c(_fp(A, left, _near(entry, 120), 40, 45))
    _put(D, "StandFan", _stand_fan(x, y, left))
    _put(D, "LaundryBasket", [_fit("laundry_basket", _fp(A, entry, -5, 45, 35), entry, 0, 55, Plastic="blue")])
    _put(D, "Mirror", [_fit("mirror_stand", _fp(A, entry, -52, 40, 5), entry, 0, 150)])   # a standing mirror against the wall
    _put(D, "Bin", [_fit("pedal_bin", _fp(A, entry, 60, 25, 25), entry, 0, 35, Steel="white")])
    _put(D, "Clock", [_model("wall_clock", _fp(A, entry, 20, 32, 5), OPP[entry], 200)])
    _fan(D, *A.centre(), A.h - 35)
    return _done(D)


# ======================= block and estate (A2, A3, A4, A5) =======================
def dress_hdb_corridor(ch, area, seed=0, **opts):
    """A2 HDB corridor or lift lobby: single-loaded corridor, parapet on one long side, unit gates and doors on
    the other, shoe racks 0.3 deep keeping 1.2 clear, LED battens (one tired), lifts at an end wall."""
    D = _begin(ch, area, "hdb_corridor", seed, opts)
    A = D.area
    longs = ("S", "N") if A.w >= A.d else ("W", "E")
    busy = {s: sum(o["side"] == s for o in A.openings) for s in "NSEW"}
    parapet = opts.get("parapet") or min(longs, key=lambda s: busy[s])
    units, L = OPP[parapet], _len(A, parapet)
    ends = [s for s in "NSEW" if s not in longs]
    for i, t in enumerate(range(120, int(L) - 200, 800)):              # a unit: timber door, steel gate 10 cm out
        fp = _fp(A, units, t, 100, 26)
        door = [_fit("door", _seg(_strip(fp, units, 18), units, 0.05, 0.95), units, 0, 210, Leaf="wood"),
                _fit("gate", _strip(fp, OPP[units], 6), units, 0, 210)]
        if i == 1:
            _look(D, "Couplet", _strip(_seg(fp, units, 0.0, 0.12), OPP[units], 0.3), 100, 180,
                  "A red paper couplet by the gate, bleached pink on the side that gets the sun.", mat="red", dress=door)
        else:
            _put(D, "Unit", door)
        fp = _fp(A, units, t + 110, 90, 32)                             # shoe rack beside the gate, the family's shoes on it
        rack = [_fit("shoe_rack", fp, units, 0, 50)]
        if i == 0:
            _look(D, "SmallShoes", _piece(fp, units, 0.7, 16, 14, 8), 50, 57, "One pair on the rack much smaller than the rest, the velcro worn grey.",
                  mat="red", dress=rack)
        else:
            _put(D, "ShoeRack", rack)
    for i, t in enumerate(range(200, int(L) - 100, 450)):                # pots on the parapet ledge
        fp = _fp(A, parapet, t, 30, 25, 4)
        pot = [_model("plant_pot", fp, OPP[parapet], 100, grow=0.6)]
        if i == 1:
            _look(D, "Plant", fp, 100, 135, "Money plant on the ledge, its leaves gone soft and yellow at the edges.", mat="green")
        else:
            _put(D, "Pot", pot)
    end = next((s for s in ends if not busy[s]), ends[0])                # lifts at an end wall without a doorway
    fp = _fp(A, end, None, min(210, _len(A, end) - 10), 12)            # one lift door, or two where the wall allows
    doors = ((0, 0.48), (0.52, 1)) if _len(A, end) >= 220 else ((0, 0.75),)
    _put(D, "Lifts", [_fit("lift_doors", _seg(fp, end, a, b), end, 0, 240) for a, b in doors])
    _look(D, "LiftCert", _fp(A, OPP[end], 20, 30, 2) if busy[OPP[end]] == 0 else _fp(A, units, -40, 30, 2), 130, 170,
          "The lift's inspection certificate, signed in a hand too neat to read.")
    _put(D, "HoseReel", [_fit("hose_reel", _fp(A, units, -110, 75, 25), units, 75, 150)])
    _put(D, "Riser", [_fit("dry_riser", _fp(A, units, 600, 30, 25), units, 0, 190)])
    _put(D, "Bicycle", [_fit("bicycle", _fp(A, units, 1000, 170, 55, 15), units, 0, 100, Frame="red")])
    for i, t in enumerate(range(300, int(L) - 100, 700)):
        x, y = _c(_fp(A, units, t, 0, 0, 50))
        _tube(D, x, y, A.h - 6, _axis(units), k=5500, i=3.0, r=500, flicker=(i == 1))
    if any(w["room"] == A.name and w["side"] == parapet for w in ch.windows):   # an open parapet: the coping the pots stand on
        D.ch.prop(D._name("Coping"), *_slab(_strip((A.x0, A.y0, A.x1, A.y1), parapet, 30), 92, 100, "concrete"))
    _walk(D, _band(A, parapet, 45, 0.2, 0.7), body="quinn", speed=100, pause=8)
    _walk(D, _band(A, units, 70, 0.9, 0.3), body="manny", speed=140, pause=2)
    return _done(D)


def dress_void_deck(ch, area, seed=0, **opts):
    """A3 void deck: columns on a 7 m grid along the edges, letterbox bank about 5 x 1.8, stone table 0.9
    with four stools, bicycle rack, notice board, vending machine, rat-bait box, LED battens on columns."""
    D = _begin(ch, area, "void_deck", seed, opts)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    H = min(A.h, 320)
    fp = _fp(A, back, None, 500, 40)
    bank = _tiles(fp, back, 0, 180, "letterboxes", 120)
    _look(D, "Letterbox", _strip(_dot(fp, back, 0.3, 26), OPP[back], 6), 112, 136,
          "One letterbox so full of flyers its flap won't close.", dress=bank) or _put(D, "Letterboxes", bank)
    fp = _fp(A, entry, 60, 120, 8, 30)
    _look(D, "Notice", fp, 0, 190, "A notice about feeding pigeons, the corners curling under the glass.") or \
        _look(D, "Notice", _fp(A, entry, -60, 120, 8, 30), 0, 190, "A notice about feeding pigeons, the corners curling under the glass.")
    fp = _fp(A, right, None, 320, 175)                                  # bicycle rack, one bike long abandoned in it
    rack = [_fit("bike_rack", _strip(fp, right, 60), right, 0, 70)]
    _look(D, "OldBicycle", _seg(fp, right, 0.2, 0.37), 0, 100,
          "A bicycle chained to the rack, both tyres flat, the chain rusted to the frame.", mat="dark", dress=rack) or \
        _put(D, "BikeRack", rack)
    L = _len(A, left)
    for side in (left, right):                                          # columns along the two side edges
        for i, t in enumerate(range(0, int(_len(A, side)) - 59, 700)):
            fp = _fp(A, side, t, 60, 60)
            parts = [_fit("column", fp, side, 0, H, Body="white"),
                     _stretch("tube_light", _strip(_slice(fp, side, 60, 66), OPP[side], 6), OPP[side], 248, 254)]
            if i == 1:
                parts.append(_fit("aed", _seg(_slice(fp, side, 60, 78), side, 0.17, 0.83), side, 120, 170))   # defibrillator
            if _put(D, "Column", parts):
                x, y = _c(_fp(A, side, t, 60, 0, 70))
                D.lamp("ColumnLight", (x, y, 245), 5500, 30.0, 900)  # about 5 lx below: void decks outshine the street
    x, y = _c(_fp(A, left, None, 200, 200, 120))                       # stone chess table and four stools
    _put(D, "ChessTable", _table(x, y, 90, 90, 75, "concrete", "cylinder", "concrete") + _ring(x, y, 4, 72, _stool))
    _put(D, "Vending", [_slab(_fp(A, back, 40, 100, 80), 0, 183, "red", facing(FAB_WATER, back))])
    _put(D, "RatBait", [_fit("rat_bait", _fp(A, left, 70, 25, 20, 2), left, 0, 12)])
    for t in (-40, 230):
        _put(D, "Bench", _bench(_fp(A, back, t, 180, 45), back))
    _put(D, "Bin", [_fit("litter_bin", _fp(A, entry, -250, 50, 45, 20), entry, 0, 95)])
    fp = _fp(A, right, -300, 60, 240, 120)                              # chalk hopscotch
    _put(D, "Hopscotch", [_slab(_seg(fp, right, a, a + 0.16), 0, 0.5, "white") for a in (0.0, 0.2, 0.4, 0.6, 0.8)])
    _put(D, "CCTV", [_fit("cctv", _fp(A, entry, 2, 20, 30), entry, 278, 298)])
    cx, cy = A.centre()
    _birds(D, [(cx - A.w * 0.25, cy + A.d * 0.2), (cx + A.w * 0.22, cy - A.d * 0.18), (cx + A.w * 0.3, cy + A.d * 0.25)])
    x, y = _c(_fp(A, left, None, 0, 0, 240))
    _walk(D, [(x, y), _c(_fp(A, left, L * 0.3, 0, 0, 240))], body="manny", speed=90, pause=12)
    _walk(D, _band(A, back, 140, 0.2, 0.8) + _band(A, right, 150, 0.7, 0.3), body="quinn", speed=115)
    return _done(D)


def dress_wake(ch, area, seed=0, **opts):
    """A4 funeral wake at a void deck (bay about 8 x 12): coffin under drapes at the back, altar table with
    portrait, candles and fruit on green carpet, reception table at the entrance, about 10 round tables
    1.2-1.5 with plastic chairs along the sides, wreath stands 1.8 high, joss-paper bin, standing fans."""
    D = _begin(ch, area, "wake", seed, opts)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    fp = _fp(A, back, None, 420, 330)                                   # the altar zone
    coffin, table = _seg(_strip(fp, back, 110), back, 0.26, 0.74), _seg(_strip(_strip(fp, OPP[back], 220), back, 70), back, 0.28, 0.72)
    altar = [_slab(fp, 0, 2, "green"), _fit("screen_divider", _strip(fp, back, 50), back, 0, 260, Fabric="white"),
             _model("coffin", _inset(coffin, 15), "E" if back in "NS" else "N", 2, grow=1.2),
             _fit("offering_table", table, back, 2, 82 + 20, Cloth="white")]
    if _look(D, "Portrait", _strip(_seg(_strip(table, back, 6), back, 0.4, 0.6), back, 4), 96, 156,
             "The portrait is from years ago. The collar is a style nobody wears now.", dress=altar):
        D.lamp("Candles", (*_c(table), 120), 1800, 1.5, 300)
    fp = _fp(A, left, _near(entry, 140), 180, 60)
    _look(D, "CondolenceBook", _dot(fp, left, 0.35, 28), 75, 78, "The condolence book: names in different pens, some in English, some not.",
          dress=_clothed(fp) + [_fit("box_row", _dot(fp, left, 0.75, 30), left, 75, 100, Box="red")] + _chair(*_c(_fp(A, left, _near(entry, 160), 44, 44, 85)), left, "red"))
    x, y = _c(_fp(A, right, _near(entry, 160), 200, 200, 10))
    _look(D, "Mahjong", _sq(x, y, 70, 70), 75, 78, "A mahjong hand left face down mid-game, the tea beside it gone cold.",
          mat="green", dress=_table(x, y, 90, 90, 75, "wood") + _ring(x, y, 4, 68, _chair, a0=0, mat="red"))
    for side in (left, right):                                          # round tables down both sides
        for t in range(380, int(_len(A, side)) - 120, 270):
            x, y = _c(_fp(A, side, _far(entry, t), 240, 240, 5))
            _put(D, "RoundTable", _table(x, y, 130, 130, 75, "white", "cylinder") + _ring(x, y, 6, 95, _chair, mat="red"))
    for side, t in ((left, 20), (right, 20), (left, 120), (right, 120)):
        _put(D, "Wreath", [_fit("wreath", _fp(A, side, _far(entry, t), 70, 40), side, 0, 175)])
    for t in (-30, 30):
        fp = _fp(A, entry, t, 60, 60, 120)
        if _put(D, "JossBin", [_fit("joss_bin", fp, entry, 0, 80)]):
            _put(D, "PaperHouse", [_fit("paper_house", _fp(A, entry, t * 3, 60, 50, 120), entry, 0, 120)])
            break
    fp = _fp(A, left, _far(entry, 350), 180, 60)
    _put(D, "Snacks", _clothed(fp) + [_fit("box_row", _dot(fp, left, a, 22), left, 75, 90, Box=m) for a, m in ((0.2, "orange"), (0.5, "paper"), (0.8, "blue"))])
    for side in (left, right):
        x, y = _c(_fp(A, side, _far(entry, 340), 45, 40, 2))
        _put(D, "StandFan", _stand_fan(x, y, side))
        for i, t in enumerate((0.3, 0.7)):
            x, y = _c(_fp(A, side, _len(A, side) * t, 0, 0, 200))
            _tube(D, x, y, 262, _axis(side), k=5200, i=4.0, r=700, flicker=(side == left and i == 1))
            _fan(D, x, y, 240, span=90, rate=150)
    _walk(D, _band(A, left, 300, 0.35, 0.65), body="quinn", speed=95, pause=10)
    _walk(D, _band(A, right, 300, 0.6, 0.3), body="manny", speed=105, pause=6)
    return _done(D)


def dress_getai(ch, area, seed=0, **opts):
    """A5 getai on a field or car park: stage deck about 11 x 7 x 1.3, truss about 6.5 high, LED wall, speaker
    stacks on scaffold, rows of red plastic chairs 0.9 apart with the front row left empty, offering table,
    generator, mixing desk under a canopy."""
    D = _begin(ch, area, "getai", seed, opts)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    sw = min(1100, _len(A, back) - 600)
    fp = _fp(A, back, None, sw, 700, 30)
    front = _strip(fp, OPP[back], 30)
    stage = [_fit("stage", fp, back, 0, 130, Skirt="red"),
             _slab(_seg(_strip(fp, back, 25), back, 0.1, 0.9), 130, 530, "screen", f"{_CM}/lsw_getai_backdrop/@{_YAW[OPP[back]]}!")]
    stage += [_fit("truss_tower", _strip(_strip(fp, s, 30), e, 30), back, 0, 650) for s in (back, OPP[back]) for e in (TURN[back], OPP[TURN[back]])]
    stage += [_fit("truss", front, back, 620, 650), _fit("truss", _strip(fp, back, 30), back, 620, 650),
              _fit("banner", _seg(_strip(front, OPP[back], 3), back, 0.1, 0.9), back, 520, 610, Cloth="red")]
    stage += [_fit("par_can", _dot(front, back, a, 30), OPP[back], 585, 617, Lens="ledpink" if k % 2 else "ledblue")
              for k, a in enumerate((0.15, 0.32, 0.5, 0.68, 0.85))]
    placed = _put(D, "Stage", stage)
    own = [p for n, p in ch.props.items() if "stage" in n.lower() and not n.startswith(A.name + "_")
           and A.x0 <= (p["lo"][0] + p["hi"][0]) / 2 <= A.x1 and A.y0 <= (p["lo"][1] + p["hi"][1]) / 2 <= A.y1]
    if not placed and own:                                              # the story built the stage: light that one
        (ax, ay, _), (bx, by, _) = own[0]["lo"], own[0]["hi"]
        front = _strip((min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)), OPP[back], 30)
    for k, a in enumerate((0.25, 0.5, 0.75)):                           # a getai is lit whichever stage went in
        x, y = _c(_seg(front, back, a, a))
        name = D.lamp("Wash", (x, y, 600), 2200 if k != 1 else 9000, 80.0, 1600)  # a getai stage is the brightest thing on the street
        if k == 1:
            D.motion("Strobe", "flicker", (x, y, 590), light=name, rate=8, sound="amb_getai")  # the PA, from the stage
    if placed:
        for a in (0.05, 0.95):
            x, y = _c(_seg(front, back, a, a))
            D.motion("Banner", "sway", (x, y, 470), size=(40, 2, 120) if back in "NS" else (2, 40, 120), mat="red", rate=6)
    for k, s in enumerate((TURN[back], OPP[TURN[back]])):               # speaker stacks beside the deck
        fp = _strip(_fp(A, back, None, sw + 300, 160, 60), s, 130)
        _put(D, "Speakers", [_fit("speaker_stack", fp, back, 0, 400)])
    rows = [_fp(A, back, None, 0, 0, 30 + 700 + 180 + 90 * r) for r in range(5)]
    for r, (x0, y0, _, _) in enumerate(rows):                           # two blocks of chairs either side of an aisle
        for sgn in (-1, 1):
            seats = []
            for k in range(6):
                off = sgn * (180 + 55 * k)
                cx, cy = (x0 + off, y0) if back in "NS" else (x0, y0 + off)
                seats.append(_chair(cx, cy, back, "red"))
            parts = [p for s in seats for p in s]
            if r == 0 and sgn == -1:
                (lo, hi, _, shape) = seats[0][0]                         # the first seat is the thing to look at
                _look(D, "FrontRow", (*lo[:2], *hi[:2]), lo[2], hi[2],
                      "The front row is set out like the others. Nobody sits in it.", mat="red",
                      dress=[p for s in seats[1:] for p in s], shape=shape)
            else:
                _put(D, "Chairs", parts)
    fp = _fp(A, left, _far(entry, 30 + 720), 150, 60, 40)
    _look(D, "Offerings", fp, 0, 80, "Oranges stacked on the offering table, the incense burnt to red stubs.", mat="red",
          dress=[_fit("offering_table", fp, left, 0, 100, Cloth="red")])
    fp = _fp(A, right, _far(entry, 5), 180, 90, 5)
    _look(D, "Generator", fp, 0, 120, "The generator thrums. A cable runs from it under a rubber mat.", mat="green",
          dress=[_slab(_fp(A, back, 5 if right in "WS" else -5, (A.w if back in "NS" else A.d) * 0.25, 12, 5), 0, 2, "dark")])   # the rubber cable mat
    _put(D, "Organiser", _table(*_c(_fp(A, right, _far(entry, 30 + 740), 150, 70, 60)), *_sz(right, 150, 70), 75, "white")
         + _chair(*_c(_fp(A, right, _far(entry, 30 + 740), 44, 44, 5)), OPP[right], "red"))
    fp = _fp(A, entry, _len(A, entry) * 0.62, 300, 300, 250)            # mixing desk under a canopy
    _put(D, "MixingDesk", [_fit("gazebo", fp, entry, 0, 240), _fit("table_metal", _inset(fp, 75), entry, 0, 75),
                           _fit("mixing_desk", _inset(_strip(_inset(fp, 75), entry, 60), 15), entry, 75, 87)])
    _walk(D, _band(A, left, 130, 0.2, 0.6), body="quinn", speed=105, pause=6)
    _walk(D, _band(A, right, 130, 0.25, 0.55), body="manny", speed=110, pause=5)
    return _done(D)


# ======================= street (A6, A7) =======================
SHELTER_TURN = 90  # the shelter model is long along its Y; this turns it along the kerb, open side to the road


def dress_bus_stop(ch, area, seed=0, **opts):
    """A6 bus stop: bay about 3.5 deep on the road edge, 0.15 kerb with drainage slots every 3 m, shelter
    about 2.5 deep x 2.7 clear on grey steel with a green roof, route pole at the front, PIDS, ad panel,
    bollards; a 12 m bus pulls in and stops. opts road= the road edge (default: opposite the entry)."""
    D = _begin(ch, area, "bus_stop", seed, opts)
    A = D.area
    entry = _sides(A, opts)[0]
    road = opts.get("road") or OPP[entry]
    L, side = _len(A, road), TURN[road]
    bus_lane = _lane_clear(D, road, 175)
    for t in range(0, int(L), 600):                                    # kerb with a yellow bay line
        fp = _fp(A, road, t, min(598, L - t), 30, 350)
        _put(D, "Kerb", _tiles(fp, road, 0, 15, "kerb", 100, Stone="concrete") + [_slab(_strip(fp, road, 10), 15, 15.3, "yellow")]
             + [_fit("drain", _piece(_strip(fp, OPP[road], 40), road, a, 60, 40), road, -1, 0.5) for a in (0.25, 0.75)])
    sl = min(1500, L - 400)
    t0 = (L - sl) / 2
    for b in range(3):                                                  # the shelter in three bays
        fp = _fp(A, road, t0 + b * sl / 3, sl / 3 - GAP - 1, 250, 430)
        bay = [_slab(fp, 0, 285, "metal", facing(FAB_SHELTER, OPP[road], SHELTER_TURN))]   # Fab: one shelter per bay
        if b == 1:                                                      # the arrival display under the roof
            bay.append(_fit("info_screen", _seg(_strip(fp, road, 8), road, 0.3, 0.6), road, 228, 258, Screen="screen"))
        if b == 2:
            panel = _strip(_strip(fp, OPP[TURN[road]], 130), OPP[road], 24)
            bay.append(_fit("ad_panel", panel, OPP[road], 0, 230))
            _look(D, "Poster", _strip(_seg(panel, road, 0.3, 0.7), road, 2), 140, 180,
                  "The poster in the ad panel has come loose at one corner.", dress=bay)
        else:
            _put(D, "Shelter", bay)
    x, y = _c(_fp(A, road, t0 + sl + 120, 12, 12, 400))
    _look(D, "RouteTile", _sq(x, y, *_sz(road, 40, 4)), 140, 175, "A route tile for a service that stopped running some time back.",
          mat="green", dress=[_fit("route_pole", _sq(x, y, *_sz(road, 45, 12)), OPP[road], 0, 300)])
    fp = _fp(A, road, t0 - 150, 90, 15, 640)
    _look(D, "InfoBoard", fp, 0, 190, "The timetable behind the scratched case has faded to the colour of weak tea.")
    for t in (t0 - 60, t0 + sl + 40):                                   # bollards at the shelter ends
        x, y = _c(_fp(A, road, t, 15, 15, 420))
        _put(D, "Bollard", [_fit("bollard", _sq(x, y, 15, 15), road, 0, 90)])
    for t in (t0 - 260, t0 + sl + 300):                                 # tactile strip at the ramp
        _one(D, "Tactile", _fp(A, road, t, 120, 60, 382), 0, 1, "yellow")
    x, y = _c(_fp(A, road, t0 + sl + 400, 20, 20, 395))
    lamp, (hx, hy) = _street_lamp(x, y, road)
    if _put(D, "StreetLamp", lamp, check=[_slab(_sq(x, y, 20, 20), 0, 900, "metal")]):
        D.lamp("StreetLight", (hx, hy, 880), 2200, 80.0, 1500)  # about 1 lx at the kerb, room level: exposure is fixed
    _put(D, "Bin", [_fit("litter_bin", _fp(A, road, t0 - 120, 50, 45, 420), road, 0, 95)])
    x, y = _c(_fp(A, road, None, 0, 0, 550))
    if A.x0 <= x <= A.x1 and A.y0 <= y <= A.y1:                         # under the shelter roof, when the area holds the shelter
        D.lamp("ShelterLight", (x, y, 262), 5000, 10.0, 600)
    if bus_lane:
        _pass(D, "bus", road, 175, 150, sign=KEEP_LEFT[OPP[road]], extra=1400, period=16.0, gap=40.0, dwell=10.0)
    _birds(D, [_c(_fp(A, road, t0 - 300, 0, 0, 500)), _c(_fp(A, road, t0 + sl + 250, 0, 0, 460))], size=(30, 14, 20))
    _walk(D, [_c(_fp(A, road, t0 + sl * f, 0, 0, 400)) for f in (0.1, 0.45)], body="quinn", speed=100, pause=9)
    _walk(D, [_c(_fp(A, road, t0 + sl * f, 0, 0, 720)) for f in (0.6, 0.95)], body="manny", speed=105, pause=7)
    return _done(D)


def dress_street(ch, area, seed=0, **opts):
    """A7 estate road: two 3.5 m lanes on the road edge with a dashed centre line, kerb and drain, a verge
    with trees, footpath with LED street lamps, bollards, a switch box; cars pass both ways, a bus now and
    then. opts road= the road edge (default: opposite the entry)."""
    D = _begin(ch, area, "street", seed, opts)
    A = D.area
    entry = _sides(A, opts)[0]
    road = opts.get("road") or OPP[entry]
    L = _len(A, road)
    far, near = _lane_clear(D, road, 175), _lane_clear(D, road, 525)
    _look(D, "OilStain", _fp(A, road, L * 0.3, 150, 90, 230), 0, 0.5, "An oil stain by the kerb, the shape of an island on a map.", mat="dark")
    fp = _fp(A, road, L * 0.7, 120, 50, 900)
    # the Prologue's utility box, its doors to the road (a bare 1.2 m green cube filled the window in Ch21's getai shot)
    _look(D, "SwitchBoxLook", fp, 0, 130, "A tag sprayed on the switch box, painted over in a grey that doesn't match.", mat="green",
          dress=[_model("utility_box", fp, road, grow=1.2, mat="green")])
    for t in range(150, int(L) - 300, 600):                            # dashed centre line
        _one(D, "LaneMark", _fp(A, road, t, 300, 12, 344), 0, 0.5, "white")
    for t in range(0, int(L), 600):
        fp = _fp(A, road, t, min(598, L - t), 60, 700)
        _put(D, "Kerb", _tiles(_strip(fp, OPP[road], 20), road, 0, 15, "kerb", 100, Stone="concrete")
             + _tiles(_strip(fp, road, 40), OPP[road], 0, 3, "drain", 60))
    for i, t in enumerate(range(200, int(L) - 100, 800)):              # trees in the verge, lamps between
        x, y = _c(_fp(A, road, t, 30, 30, 800))
        _put(D, "Tree", [_slab(_sq(x, y, 560, 560), 0, 600, "green", f"{_TREE}@{(i * 97) % 360}"), _fit("tree_guard", _sq(x, y, 110, 110), road, 0, 3)],
             check=[_slab(_sq(x, y, 110, 110), 0, 320, "wood")])
        if i % 2 == 0:
            x, y = _c(_fp(A, road, t + 400, 18, 18, 760))
            lamp, (hx, hy) = _street_lamp(x, y, road)
            if _put(D, "StreetLamp", lamp, check=[_slab(_sq(x, y, 20, 20), 0, 900, "metal")]):
                D.lamp("StreetLight", (hx, hy, 880), 2400, 80.0, 1500)
    for t in (L * 0.45, L * 0.45 + 150, L * 0.45 + 300):
        x, y = _c(_fp(A, road, t, 15, 15, 740))
        _put(D, "Bollard", [_fit("bollard", _sq(x, y, 15, 15), road, 0, 90)])
    _put(D, "Bin", [_fit("litter_bin", _fp(A, road, L * 0.55, 50, 45, 760), road, 0, 95)])
    _put(D, "BlockSign", [_fit("block_sign", _fp(A, road, L * 0.12, 150, 20, 1000), OPP[road], 0, 160)])
    _put(D, "Motorcycle", [_fit("scooter", _fp(A, road, L * 0.85, 185, 70, 770), road, 0, 115, Body="red")])
    if far:
        _pass(D, "car", road, 175, 72, sign=KEEP_LEFT[road], period=7.0, gap=11.0)
        _pass(D, "bus", road, 175, 150, sign=KEEP_LEFT[road], period=9.0, gap=70.0, phase=20.0, extra=1800)
    if near:
        _pass(D, "car", road, 525, 72, sign=KEEP_LEFT[OPP[road]], period=6.5, gap=17.0, phase=4.0)
    _birds(D, [_c(_fp(A, road, L * f, 0, 0, 840)) for f in (0.2, 0.62)])
    _walk(D, _band(A, road, 880, 0.1, 0.5), body="quinn", speed=110, pause=3)
    _walk(D, _band(A, road, 940, 0.9, 0.55), body="manny", speed=125, pause=2)
    return _done(D)


def dress_car_park(ch, area, seed=0, **opts):
    """A7 car park (surface, or multi-storey when it is a room): 90-degree lots 2.4 x 4.8 on both long edges
    of a 6 m aisle, kerb stoppers, columns every three lots (7.5 m bays), height bar about 2.1 at the
    entry, motorcycle lots, convex mirror; a car noses round, pigeons, a man washing his car."""
    D = _begin(ch, area, "car_park", seed, opts)
    A = D.area
    entry = _sides(A, opts)[0]
    rows = ("S", "N") if A.w >= A.d else ("W", "E")
    fp = _fp(A, rows[0], _len(A, rows[0]) * 0.4, 240, 480)
    _look(D, "OilStain", _seg(_inset(fp, 40), rows[0], 0.2, 0.8), 0, 0.5,
          "An oil stain in the empty lot, the shape of a coastline.", mat="dark",
          dress=[_slab(_strip(fp, TURN[rows[0]], 10), 0, 0.5, "white"), _fit("kerb", _seg(_strip(fp, rows[0], 60), rows[0], 0.12, 0.88), rows[0], 0, 12, Stone="concrete")])
    fp = _fp(A, rows[1], _len(A, rows[1]) * 0.6, 240, 480)
    car = _seg(_strip(fp, rows[1], 450), rows[1], 0.13, 0.87)
    _look(D, "CouponCar", car, 20, 140, "A parking coupon on the dashboard, its tabs torn for a day long past.", mat="blue",
          dress=[_slab(_strip(fp, TURN[rows[1]], 10), 0, 0.5, "white")])
    for row in rows:                                                    # lots, a column after every three
        t, k = 120, 0
        while t + 240 < _len(A, row) - 120:
            fp = _fp(A, row, t, 240 - GAP - 1, 480)
            lot = [_slab(_strip(fp, TURN[row], 10), 0, 0.5, "white"), _fit("kerb", _seg(_strip(fp, row, 60), row, 0.12, 0.88), row, 0, 12, Stone="concrete"),
                   _slab(_dot(_strip(fp, OPP[row], 40), row, 0.5, 30), 0, 0.5, "white")]
            if D.rng.random() < 0.6:                                    # a parked saloon, nose in or out (KitBash3D sedan)
                body = _seg(_strip(fp, row, 470), row, 0.05, 0.95)
                kind = D.rng.choice(("sedan", "sedan_red", "sedan_white", "sedan_blue", "sedan_dark"))
                lot.append(_model(kind, body, D.rng.choice((row, OPP[row])), grow=1.0))
            _put(D, "Lot", lot)
            t, k = t + 240, k + 1
            if k % 3 == 0:
                fp = _fp(A, row, t, 60, 60)
                if _put(D, "Column", [_fit("column", fp, row, 0, A.h if A.is_room else 300, Skirt="yellow")]):
                    x, y = _c(_fp(A, row, t, 60, 0, 70))
                    D.lamp("Light", (x, y, (A.h if A.is_room else 300) - 30), 5500, 4.0 if A.is_room else 30.0, 800)
                t += 62
    ends = [s for s in "NSEW" if s not in rows]
    gate = next((s for s in ends if any(o["side"] == s for o in A.openings)), ends[0])
    fp = _fp(A, gate, None, 640, 20, 130)                              # height bar across the entry
    _put(D, "HeightBar", [_fit("height_gantry", _deep(fp, gate, 20), gate, 0, 240)])
    other = OPP[gate]
    fp = _fp(A, other, 520, 300, 250)
    _put(D, "Motorcycles", [_slab(_strip(fp, TURN[other], 8), 0, 0.5, "white"),
                            _fit("scooter", _inset(_seg(fp, other, 0.08, 0.32), 30), TURN[other], 0, 115, Body="dark"),
                            _fit("scooter", _inset(_seg(fp, other, 0.41, 0.65), 30), OPP[TURN[other]], 0, 115, Body="red")])
    x, y = _c(_fp(A, other, -40, 20, 20, 30))
    _put(D, "Mirror", [_fit("traffic_mirror", _sq(x, y, *_sz(other, 60, 25)), OPP[other], 0, 280)], check=[_slab(_sq(x, y, 20, 20), 0, 200, "metal")])
    x, y = _c(_fp(A, other, 40, 20, 20, 30))
    _look(D, "CouponSign", _sq(x, y, *_sz(other, 70, 10)), 0, 180, "A coupon sign, one line corrected by hand in marker.", mat="white")
    _pass(D, "car", rows[0], 480 + 150, 72, extra=800, period=9.0, gap=25.0)
    _birds(D, [_c(_fp(A, rows[1], _len(A, rows[1]) * f, 0, 0, 520)) for f in (0.3, 0.75)])
    _walk(D, [_c(_fp(A, rows[1], _len(A, rows[1]) * 0.6 + d, 0, 0, 500)) for d in (-60, 260)], body="manny", speed=90, pause=10)
    return _done(D)


# ======================= public places (A8, A9, A10, A11) =======================
def dress_hawker(ch, area, seed=0, **opts):
    """A8 hawker centre: stalls about 3.0 frontage x 3.3 deep along the back with stainless fronts, lit
    signboards, tiled partitions and a wok, stock pot and bowls on the back counter, a drink stall's glass
    chiller, fixed tables 0.75 high with stools 1.2 apart, tray-return rack, HVLS fans overhead; mynas at the
    tables, a cleaner on her round."""
    D = _begin(ch, area, "hawker", seed, opts)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    H = min(A.h, 550)
    if area in ch.grounds:                   # open-sided: a roof on four columns (the fans and battens hung from the sky)
        H = 600
        ch.prop(D._name("Roof"), (A.x0, A.y0, H), (A.x1, A.y1, H + 25), "concrete")
        for x, y in ((A.x0 + 40, A.y0 + 40), (A.x1 - 40, A.y0 + 40), (A.x0 + 40, A.y1 - 40), (A.x1 - 40, A.y1 - 40)):
            lo, hi, _, shape = _fit("column", _sq(x, y, 40, 40), "S", 0, H, Body="concrete")
            ch.prop(D._name("Column"), lo, hi, "concrete", shape)
    n = int((_len(A, back) - 120) // 312)
    t0 = (_len(A, back) - n * 312) / 2
    for i in range(n):                                                  # a row of stalls
        fp = _fp(A, back, t0 + i * 312, 310, 330)
        front = _strip(fp, OPP[back], 60)
        stall = [_fit("stall_shell", fp, back, 0, 250, Tile="w_tiled"),                # tiled walls, stainless counters, display case
                 _model(f"hawker_sign{i % 5}", _strip(front, OPP[back], 10), OPP[back], 240)]          # its lit signboard
        if i % 5 != 4:                                                  # a cooking stall: wok, stock pot, bowls (not DRINKS)
            stall.append(_model("hawker_kit", _seg(_strip(_strip(fp, back, 60), OPP[back], 52), back, 0.04, 0.96), OPP[back], 90))
        if i == n - 1:
            stall.append(_fit("drink_chiller", _seg(_strip(_strip(fp, OPP[back], 140), back, 70), back, 0.55, 0.95), back, 0, 190))
        if i == 1:
            _look(D, "PriceList", _strip(_seg(front, back, 0.35, 0.6), OPP[back], 2), 110, 170,
                  "The price list, one price covered with masking tape and inked again.", dress=stall)
        else:
            _put(D, "Stall", stall)
        x, y = _c(_strip(fp, OPP[back], 40))
        D.lamp("Signboard", (x, y, 230), 3000, 3.0, 400)
        _tube(D, *_c(_strip(fp, OPP[back], 150)), H - 10, _axis(back), k=5000, i=3.0)
    for side in (left, right):                                          # tables in rows along the sides
        for inset in (110, 410):
            for t in range(200, int(_len(A, side)) - 330 - 90, 300):
                x, y = _c(_fp(A, side, _near(entry, t), 0, 0, inset))
                seats = _table(x, y, 75, 75, 75, "white", "cylinder") + _ring(x, y, 4, 62, _stool, mat="green")
                if side == left and inset == 110 and t == 500:
                    _look(D, "Tissue", _sq(x + 15, y + 15, 12, 8), 75, 79, "A packet of tissues on the table. The seat is taken.",
                          mat="white", dress=seats)
                else:
                    _put(D, "Table", seats)
    fp = _fp(A, entry, -40, 150, 50, 2)                                 # tray-return rack
    rack = [_fit("tray_rack", fp, entry, 0, 170)]
    _look(D, "TrayPoster", _seg(_strip(fp, OPP[entry], 2), entry, 0.3, 0.7), 175, 178,
          "A cartoon tray on the poster gives a thumbs up. Trays stack on the tables anyway.", dress=rack) or _put(D, "TrayRack", rack)
    _put(D, "Bin", [_fit("litter_bin", _fp(A, entry, 40, 60, 55, 2), entry, 0, 100, Body="green")])
    for f in (0.3, 0.7):
        x, y = _c(_fp(A, left, _len(A, left) * f, 0, 0, 300))
        _fan(D, x, y, H - 60, span=500, rate=45)
        x, y = _c(_fp(A, right, _len(A, right) * f, 0, 0, 300))
        _fan(D, x, y, H - 60, span=500, rate=45)
    _birds(D, [_c(_fp(A, left, _len(A, left) * f, 0, 0, 260)) for f in (0.35, 0.55)] + [_c(_fp(A, right, _len(A, right) * 0.45, 0, 0, 260))])
    _walk(D, _band(A, left, 260, 0.15, 0.8), body="quinn", speed=95, pause=8)
    _walk(D, _band(A, back, 420, 0.2, 0.8), body="manny", speed=125, pause=4)
    return _done(D)


def dress_mrt_platform(ch, area, seed=0, **opts):
    """A9 MRT underground island platform: tracks along both long walls (opts track=, default 380 cm),
    full-height screen doors about 2.4 with a header band and four 1.45 m doors per 23 m car, columns,
    stainless benches, next-train displays; 6-car trains (or as many as fit) stop on both sides."""
    D = _begin(ch, area, "mrt_platform", seed, opts)
    A = D.area
    longs = ("S", "N") if A.w >= A.d else ("W", "E")
    tr, L = opts.get("track", 380), _len(A, longs[0])
    cars = max(1, min(6, int(L // 2330)))
    t0 = (L - cars * 2330) / 2
    pw = (A.d if longs[0] in "NS" else A.w) - 2 * tr
    fp = _fp(A, longs[1], t0 + 1165, 180, 45, tr + 160)
    _look(D, "FareCard", _strip(_seg(fp, longs[1], 0.4, 0.46), OPP[longs[1]], 6), 0, 0.5,
          "A fare card face down by the bench, a cartoon sticker peeling off the back.", mat="blue",
          dress=[_fit("bench_steel", fp, longs[1], 0, 46)])
    for side in longs:                                                  # screen doors, a segment per car
        for c in range(cars):
            fp = _fp(A, side, t0 + c * 2330, 2330 - GAP - 1, 70, tr)
            seg = _tiles(_strip(fp, side, 10), side, 0, 300, "psd", 582)       # four bays a car, a door in each
            seg += [_slab(_seg(_strip(fp, OPP[side], 30), side, a - 0.02, a + 0.02), 0, 0.5, "white") for a in (0.125, 0.375, 0.625, 0.875)]
            _put(D, "ScreenDoors", seg)
    for side in longs:                                                  # columns every two cars, benches between
        for c in range(0, cars + 1, 2):                                 # the stop plunger and the durian sign on two of them
            col = [_fit("column_round", _fp(A, side, min(max(t0 + c * 2330 - 40, 0), L - 80), 80, 80, tr + 260), side, 0, A.h)]
            fp = _fp(A, side, t0 + c * 2330 - 20, 40, 3, tr + 256)
            if side == longs[0] and c == 2:
                fp = _fp(A, side, t0 + c * 2330 - 10, 20, 10, tr + 249)
                _look(D, "Plunger", fp, 110, 135, "An emergency stop plunger under a flip cover, the hinge rubbed shiny.", mat="red",
                      shape=_fit("plunger", fp, OPP[side], 0, 1)[3], dress=col) or _put(D, "Column", col)
            elif side == longs[1] and c == (2 * ((cars - 1) // 2) or 2):
                _look(D, "DurianSign", fp, 140, 180, "A no-durians sign, the fruit drawn more lovingly than it needs to be.",
                      mat="white", dress=col) or _put(D, "Column", col)
            else:
                _put(D, "Column", col)
        for c in range(1, cars, 2):
            fp = _fp(A, side, t0 + c * 2330 - 90, 180, 45, tr + 160)
            if side == longs[1] and c == 1:
                continue
            _put(D, "Bench", [_fit("bench_steel", fp, side, 0, 46)])
    ends = [s for s in "SNWE" if s not in longs]                        # Fab: a water machine and a help point at the closed end
    end = next((s for s in ends if not any(o["side"] == s for o in A.openings)), ends[-1])
    mid = _len(A, end) / 2
    _one(D, "Vending", _fp(A, end, mid - 90, 124, 98), 0, 236, "metal", facing(FAB_WATER, end))
    _one(D, "HelpPoint", _fp(A, end, mid + 50, 26, 20), 0, 155, "metal", facing(FAB_HELP, end))
    for side in longs:                                                  # the next-train display on the screen-door header
        _put_high(D, "NextTrain", [_fit("info_screen", _fp(A, side, L * 0.5 - 60, 120, 4, tr + 10), side, 250, 290, Screen="screen")])
        for t in range(int(t0) + 700, int(L) - 300, 1400):
            D.lamp("Light", (*_c(_fp(A, side, t, 0, 0, tr + pw * 0.3)), A.h - 30), 4500, 5.0, 900)
        _put(D, "Bin", [_fit("litter_bin", _fp(A, side, t0 + 2330 * 2 + 120, 50, 45, tr + 260), side, 0, 90)])
    for k, side in enumerate(longs):                                    # trains both ways
        sign = KEEP_LEFT[side]
        for i in range(cars):
            _pass(D, "train", side, tr / 2, 180, sign=sign, extra=cars * 1165 + 1500, shift=sign * ((cars - 1) / 2 - i) * 2330,
                  period=14.0, dwell=20.0, gap=70.0, phase=30.0 * k)
    _walk(D, _band(A, longs[0], tr + 110, 0.2, 0.45), body="quinn", speed=115, pause=6)
    _walk(D, _band(A, longs[1], tr + 110, 0.75, 0.55), body="manny", speed=130, pause=4)
    _walk(D, _band(A, longs[0], tr + 330, 0.6, 0.85), body="manny", speed=100, pause=12)
    return _done(D)


def dress_columbarium(ch, area, seed=0, **opts):
    """A10 columbarium corridor: walls of niches about 0.3 x 0.3 x 0.4 deep in nine tiers (about 3 m) along
    both long walls, marble plaques with gold lettering, a movable ladder, an offering shelf; tubes in the
    corridor, sparrows at the open end, a family wiping a plaque."""
    D = _begin(ch, area, "columbarium", seed, opts)
    A = D.area
    longs = ("S", "N") if A.w >= A.d else ("W", "E")
    H = min(300, A.h - 20)

    def bay(fp, side, k):
        """A 2 m bay of niches: granite frame, marble plaques with photos, brass and gilt (lsw_niche_wall), at most a
        fifth taller than modelled."""
        return [_fit("niche_wall", fp, side, 0, min(H, 264))]

    fp = _fp(A, longs[0], 240, 196, 40)
    _look(D, "Surnames", _strip(_seg(fp, longs[0], 0.35, 0.65), OPP[longs[0]], 2),
          140, 170, "Two plaques side by side with the same surname. One's gold is still bright.", mat="marble", dress=bay(fp, longs[0], 2))
    fp = _fp(A, longs[1], 440, 196, 40)
    _look(D, "Photo", _dot(_strip(fp, OPP[longs[1]], 2), longs[1], 0.58, 14), 150, 168,
          "An oval photo on a plaque, faded almost to the colour of the marble.", mat="paper", dress=bay(fp, longs[1], 2))
    for side in longs:
        for t in range(40, int(_len(A, side)) - 236, 200):
            _put(D, "Niches", bay(_fp(A, side, t, 196, 40), side, 3))
    ends = [s for s in "NSEW" if s not in longs]
    closed = next((s for s in ends if not any(o["side"] == s for o in A.openings)), ends[0])
    fp = _fp(A, closed, None, 120, 50)
    _put(D, "OfferingShelf", [_fit("offering_table", fp, closed, 0, 110, Cloth="red")])
    fp = _fp(A, longs[1], 280, 60, 50, 45)                              # rolling ladder, kept off the niche face
    _look(D, "Ladder", _dot(_strip(fp, OPP[longs[1]], 2), longs[1], 0.5, 8), 115, 125,
          "A number stencilled on the ladder rail, so it goes back to the right row.", mat="white",
          dress=[_fit("rolling_ladder", fp, longs[1], 0, 220)])
    _put(D, "Bench", _bench(_fp(A, closed, 30, 150, 40, 5), closed))
    _put(D, "MopPail", [_fit("pail", _fp(A, closed, -30, 35, 35, 5), closed, 0, 35, Plastic="yellow")])
    _put(D, "Bin", [_fit("litter_bin", _fp(A, closed, -90, 40, 40, 5), closed, 0, 75)])
    open_end = OPP[closed]
    for i, t in enumerate(range(200, int(_len(A, longs[0])) - 100, 450)):
        x, y = _c(_fp(A, longs[0], t, 0, 0, 120))
        _tube(D, x, y, A.h - 6, _axis(longs[0]), k=4500, i=3.0, r=600, flicker=(i == 2))
    x, y = _c(_fp(A, open_end, None, 0, 0, 30))
    D.motion("Chime", "sway", (x, y, A.h - 40), size=(10, 10, 40), mat="metal", rate=12)
    _birds(D, [_c(_fp(A, open_end, _len(A, open_end) * f, 0, 0, 150)) for f in (0.3, 0.7)], size=(12, 6, 8))
    _walk(D, _band(A, longs[0], 110, 0.3, 0.5), body="quinn", speed=90, pause=14)
    _walk(D, _band(A, longs[1], 120, 0.8, 0.2), body="manny", speed=100, pause=6)
    return _done(D)


def dress_phone_stall(ch, area, seed=0, **opts):
    """A11 phone-repair unit in an electronics mall: L of glass counters 1.2 x 0.5 x 0.9 at the front, repair
    bench with a magnifier lamp and parts drawers, shelves of boxed phones to the ceiling at the back, a bead
    curtain to the back room (hung in a doorway in the back wall if there is one), a lit sign, cool downlights."""
    D = _begin(ch, area, "phone_stall", seed, opts, 40.0)
    A = D.area
    entry, back, left, right = _sides(A, opts)

    def counter(fp):
        return [_slab(fp, 0, 60, "white"), _slab(fp, 60, 88, "glass"), _slab(fp, 88, 90, "metal")]

    fp = _fp(A, entry, 15, 120, 50, 5)
    _look(D, "Ticket", _dot(fp, entry, 0.3, 9), 90, 91, "A repair ticket with a name spelled wrong and the model in capitals.",
          dress=counter(fp)) or _put(D, "Counter", counter(fp))
    fp = _fp(A, entry, -15, 120, 50, 5)
    _look(D, "Sticker", _strip(_seg(fp, entry, 0.4, 0.6), OPP[entry], 1), 60, 75,
          "A consumer-advisory sticker on the glass, half scraped off.", dress=counter(fp)) or _put(D, "Counter", counter(fp))
    for t in (70, 195):                                                 # the L returns along the left wall
        _put(D, "Counter", counter(_fp(A, left, _near(entry, t), 120, 50)))
    fp = _fp(A, right, _near(entry, 160), 160, 60)                      # repair bench
    bench = [_slab(fp, 72, 76, "white"), _slab(_strip(fp, TURN[right], 6), 0, 72, "white"), _slab(_strip(fp, OPP[TURN[right]], 6), 0, 72, "white"),
             _slab(_seg(_strip(fp, right, 25), right, 0.05, 0.3), 76, 106, "white"), _slab(_dot(_strip(fp, right, 10), right, 0.6, 4), 76, 135, "metal"),
             _slab(_dot(_strip(fp, right, 30), right, 0.6, 18), 128, 136, "metal", "cylinder"), _slab(_dot(fp, right, 0.85, 14), 76, 84, "dark")]
    if _look(D, "CrackedPhone", _dot(_strip(fp, OPP[right], 30), right, 0.45, 16), 76, 79,
             "A cracked phone in a parts tray, a paper tag rubber-banded to it.", mat="dark", dress=bench):
        D.lamp("Magnifier", (*_c(_dot(_strip(fp, right, 30), right, 0.6, 18)), 120), 6000, 1.5, 150)
    x, y = _c(_fp(A, right, _near(entry, 160), 0, 0, 100))
    _put(D, "Stool", _stool(x, y, r=17, h=60, mat="metal"))
    door = next((o for o in A.openings if o["side"] == back), None)
    L = _len(A, back)
    a, b = (door["a"] - (A.x0 if back in "NS" else A.y0), door["b"] - (A.x0 if back in "NS" else A.y0)) if door else (L / 2 - 45, L / 2 + 45)
    if not door:
        _one(D, "BackDoor", _fp(A, back, a, b - a, 3), 0, 200, "dark")
    for t in list(range(5, int(a) - 120, 125)) + list(range(int(b) + 5, int(L) - 120, 125)):
        _put(D, "Shelves", _shelf(D, _fp(A, back, t, 120, 40), back, A.h - 10, 6, "white", "phone_stock"))
    for k in range(6):                                                  # bead curtain strands
        x, y = _c(_fp(A, back, a + 8 + k * (b - a - 16) / 5, 0, 0, 2))
        D.motion("Beads", "sway", (x, y, 108), size=(6, 2, 190) if back in "NS" else (2, 6, 190), mat="red" if k % 2 else "fabric", rate=7, phase=k * 0.7)
    _put(D, "LightBox", [_model("stall_sign", _fp(A, left, _far(entry, 50), 200, 12), OPP[left], A.h - 80)])   # W. Lim's sign
    _one(D, "CCTV", _fp(A, right, _far(entry, 5), 18, 18), A.h - 18, A.h - 4, "dark", "cylinder")
    for f in (0.25, 0.5, 0.75):
        D.lamp("Downlight", (*_c(_fp(A, left, _len(A, left) * f, 0, 0, A.w / 2 if left in "WE" else A.d / 2)), A.h - 15), 6500, 7.0, 500)
    _walk(D, [_c(_fp(A, back, a - 80, 0, 0, 100)), _c(_fp(A, right, _near(entry, 240), 0, 0, 110))], body="manny", speed=105, pause=7)
    return _done(D)


# ======================= condominium (Part B 11) =======================
def dress_condo_living(ch, area, seed=0, **opts):
    """B11 condominium living/dining (about 6 x 4.5, ceiling 2.7-3.0): L-shaped sofa about 2.8, TV console,
    dining table, shelter door (0.7 x 1.9 opening), split air-con, desk corner with a monitor, cove light
    about 3000 K, a robot vacuum on its dock, a smart speaker's light, a cat, sheers at the balcony glass."""
    D = _begin(ch, area, "condo_living", seed, opts)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    fp = _fp(A, left, None, 180, 45)
    console = [_model("tv_stand", fp, OPP[left]), _model("tv", _seg(_strip(fp, left, 24), left, 0.1, 0.9), OPP[left], 45)]
    _look(D, "Badge", _dot(_strip(fp, OPP[left], 20), left, 0.8, 10), 45, 46, "A work badge on the console, lanyard coiled, photo face up.",
          mat="white", dress=console) or _put(D, "Console", console)
    x, y = _c(_fp(A, back, 80, 150, 186))                               # a four-seat dining set by the balcony glass
    _look(D, "Letters", _sq(x + 25, y, 24, 12), 75, 77, "Letters from the hospital on the table. None of them opened.",
          dress=_dining(x, y, back, 140, 80, 2))
    _look(D, "ShelterDoor", _fp(A, left, _near(entry, 5), 80, 10), 0, 200,
          "The shelter door is open a hand's width. Boxes inside, labels to the wall.", mat="metal")
    fp = _fp(A, back, 280, 50, 50)
    _look(D, "Plant", fp, 0, 120, "The plant by the glass has dropped most of its leaves onto the tile.", mat="green",
          shape=_stretch("plant_pot", fp, OPP[back], 0, 120)[3])
    fp = _fp(A, right, _far(entry, 5), 280, 95)                         # the sofa along the wall
    _put(D, "Sofa", _sofa(fp, right, "cushion", "teal"))
    fp = _fp(A, entry, -5, 140, 60)                                     # desk corner: monitor, keyboard, papers, a mug
    x, y = _c(_fp(A, entry, -5, 140, 60, 70))
    _put(D, "Desk", _desk(fp, entry, 75, "white") + [_fit("keyboard", _seg(_slice(fp, entry, 26, 40), entry, 0.36, 0.64), entry, 75, 77),
                     _slab(_seg(_slice(fp, entry, 15, 45), entry, 0.78, 0.93), 75, 78, "paper"),
                     _slab(_dot(_slice(fp, entry, 20, 32), entry, 0.14, 10), 75, 85, "white", FAB_MUG)]
         + _monitor(fp, entry, 75) + _stool(x, y, r=26, h=48, mat="dark"))
    _put(D, "ShoeCabinet", [_model("sideboard", _fp(A, entry, 30, 100, 35), OPP[entry])])
    fp = _fp(A, left, _near(entry, 88), 45, 45)
    if _put(D, "SideTable", [_model("side_table", fp, OPP[left]), _fit("smart_speaker", _dot(fp, left, 0.5, 10), left, 55, 72)]):
        name = D.lamp("Speaker", (*_c(fp), 75), 7000, 0.4, 80)
        D.motion("SpeakerPulse", "flicker", (*_c(fp), 73), light=name, rate=2)
    _put(D, "VacuumDock", [_fit("vacuum", _fp(A, back, 400, 36, 48), back, 0, 12)])   # the robot docked, its back to the dock
    _put(D, "Cat", [_fit("cat", _fp(A, back, 345, 45, 25, 20), back, 0, 22)])
    _put_high(D, "AirCon", [_fit("aircon", _fp(A, back, -110, 100, 25), back, 230, 262)], back)   # last: it hangs over the floor things
    _put(D, "Bookshelf", _shelf(D, _fp(A, left, _far(entry, 5), 120, 35), left, 80, 2, "wood"))
    x, y = _c(_fp(A, right, _near(entry, 115), 40, 40, 3))
    if _put(D, "FloorLamp", [_model("floor_lamp", _sq(x, y, 40, 40), OPP[right])]):
        D.lamp("FloorLampLight", (x, y, 148), 2700, 2.0, 350)
    for s in (left, right, back, entry):                                # cove light
        D.lamp("Cove", (*_c(_fp(A, s, None, 0, 0, 30)), A.h - 15), 3000, 1.5, 450)
    for k in range(2):
        x, y = _c(_fp(A, back, _len(A, back) * (0.35 + 0.3 * k), 0, 0, 15))
        D.motion("Sheer", "sway", (x, y, A.h / 2), size=(120, 2, A.h - 20) if back in "NS" else (2, 120, A.h - 20), mat="white", rate=3, phase=k)
    return _done(D)


DRESSERS = {
    "hdb_living": dress_hdb_living, "hdb_kitchen": dress_hdb_kitchen, "hdb_bathroom": dress_hdb_bathroom,
    "hdb_bedroom": dress_hdb_bedroom, "hdb_corridor": dress_hdb_corridor, "void_deck": dress_void_deck,
    "wake": dress_wake, "getai": dress_getai, "bus_stop": dress_bus_stop, "street": dress_street,
    "car_park": dress_car_park, "hawker": dress_hawker, "mrt_platform": dress_mrt_platform,
    "columbarium": dress_columbarium, "phone_stall": dress_phone_stall, "condo_living": dress_condo_living,
}
