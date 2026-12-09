"""Set dressers for homes, estates and public places: Part A of design/art/location-references.md
(plus Part B section 11 for the condominium). Called as dress(ch, area, kind, seed=0) from sets.py.

Each dresser lays real-sized props along the walls or edges (cm, Z up, floor z=0), puts down two to four
things to look at, and adds signs of life. Section numbers in the docstrings are the reference sections.

Composite objects (a table is a top and a leg) are checked once, as a whole, with sets_common.keep_clear
and then laid down part by part with the Dresser's names: Dresser.prop alone would refuse the second part,
because keep_clear compares footprints, not heights. An object keeps `margin` (default 60 cm) off the
story's things, people, cameras and player start, and GAP off other dressing.
"""
import math

from sets_common import Dresser, keep_clear, story_points, facing, FAB_WATER, FAB_HELP, FAB_SHELTER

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


# ---------------- placing ----------------
def _begin(ch, area, kind, seed, opts, margin=60.0):
    D = Dresser(ch, area, kind, seed)
    D.story, D.margin, D.count, D.looks = story_points(ch), opts.get("margin", margin), 0, 0
    D.life0 = len(ch.motions) + len(ch.walkers)
    return D


def _done(D):
    return {"props": D.count, "examines": D.looks, "skipped": D.skipped,
            "life": len(D.ch.motions) + len(D.ch.walkers) - D.life0}


def _free(D, parts):
    x0, y0 = min(p[0][0] for p in parts), min(p[0][1] for p in parts)
    x1, y1 = max(p[1][0] for p in parts), max(p[1][1] for p in parts)
    m = LOW_MARGIN if min(p[0][2] for p in parts) >= HIGH else D.margin
    return keep_clear(D.ch, D.area, (x0, y0, 0), (x1, y1, 1), GAP) and not any(
        x0 < c + m and a - m < x1 and y0 < d + m and b - m < y1 for a, b, c, d in D.story)


def _put(D, base, parts):
    """One object of parts [(lo, hi, mat, shape)], placed whole or not at all."""
    if not _free(D, parts):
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
    if not _free(D, [_slab(fp, z0, z1, mat), *dress]):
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
def _table(x, y, w, d, h=75, mat="wood", shape="box", leg="metal"):
    return [_slab(_sq(x, y, w, d), h - 4, h, mat, shape), _slab(_sq(x, y, 8, 8), 0, h - 4, leg, "cylinder")]


def _stool(x, y, face=None, r=17, h=45, mat="concrete"):
    return [_slab(_sq(x, y, 2 * r, 2 * r), h - 6, h, mat, "cylinder"), _slab(_sq(x, y, r, r), 0, h - 6, mat, "cylinder")]


def _chair(x, y, face, mat="red", back=88):
    fp = _sq(x, y, 44, 44)
    return [_slab(fp, 0, 45, mat), _slab(_strip(fp, OPP[face], 5), 45, back, mat)]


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


def _sofa(fp, side, mat="fabric"):
    return [_slab(fp, 0, 42, mat), _slab(_strip(fp, side, 20), 42, 82, mat),
            _slab(_strip(fp, TURN[side], 18), 42, 62, mat), _slab(_strip(fp, OPP[TURN[side]], 18), 42, 62, mat)]


def _counter(fp, h=88, body="white", top="concrete"):
    return [_slab(fp, 0, h - 4, body), _slab(fp, h - 4, h, top)]


def _shelf(D, fp, side, h, tiers=5, mat="metal", goods="paper"):
    """Two uprights, `tiers` boards, and a few boxes of goods on each board."""
    parts = [_slab(_strip(fp, TURN[side], 3), 0, h, mat), _slab(_strip(fp, OPP[TURN[side]], 3), 0, h, mat)]
    for k in range(tiers):
        z = 8 + k * (h - 12) / tiers
        a = D.rng.uniform(0.06, 0.5)
        parts += [_slab(fp, z, z + 2, mat),
                  _slab(_strip(_seg(fp, side, a, a + D.rng.uniform(0.15, 0.4)), side, (fp[3] - fp[1] if side in "NS" else fp[2] - fp[0]) * 0.8),
                        z + 2, z + 2 + D.rng.uniform(10, (h - 12) / tiers - 4), goods)]
    return parts


def _dining(x, y, side, w=180, d=90, per=3, mat="wood"):
    """A dining table long along wall `side`, with `per` chairs down each long side."""
    parts = _table(x, y, *_sz(side, w, d), 75, mat)
    for k in range(per):
        u = (k - (per - 1) / 2) * (w / per)
        for sgn in (-1, 1):
            cx, cy = (x + u, y + sgn * (d / 2 + 18)) if side in "NS" else (x + sgn * (d / 2 + 18), y + u)
            parts += _chair(cx, cy, ("N" if sgn < 0 else "S") if side in "NS" else ("E" if sgn < 0 else "W"), mat, 95)
    return parts


def _pole(x, y, h, head, mat="metal", r=12):
    """A post with something on top: head = (sx, sy, height, mat)."""
    return [_slab(_sq(x, y, r, r), 0, h, mat, "cylinder"), _slab(_sq(x, y, head[0], head[1]), h, h + head[2], head[3])]


# ---------------- life ----------------
def _axis(side):
    return "x" if side in "NS" else "y"


def _fan(D, x, y, z, span=125, rate=200.0):
    return D.motion("Fan", "fan", (x, y, z), size=(span, 14, 2), mat="white", rate=rate)


def _tube(D, x, y, z, along="x", k=5000, i=4.0, r=700, flicker=False):
    """A ceiling batten (a fitting and its light); flicker=True for a tired one."""
    _put(D, "Tube", [_slab(_sq(x, y, *((120, 8) if along == "x" else (8, 120))), z, z + 4, "lamp")])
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


def _walk(D, pts, body="manny", speed=80.0, pause=4.0):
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
    if _look(D, "Altar", fp, 0, 90, "Oranges going soft on the plate. Nobody has cleared the joss-stick ash.",
             mat="wood", dress=[_slab(_dot(fp, back, 0.5, 14), 90, 102, "gold", "cylinder"),
                                _slab(_dot(fp, back, 0.2, 9), 90, 98, "orange", "cylinder"),
                                _slab(_dot(fp, back, 0.8, 9), 90, 98, "orange", "cylinder"),
                                _slab(_seg(_strip(fp, back, 10), back, 0.4, 0.6), 90, 122, "paper")]):
        D.lamp("AltarLamp", (*_c(fp), 112), 1800, 0.6, 150)
    _look(D, "Certificate", _fp(A, left, _near(entry, 60), 30, 2), 125, 170,  # no calendar: the tear-off one is the game's only countdown
          "A school certificate in a frame. The name has faded in the afternoon sun.")
    _look(D, "ShelterDoor", _fp(A, back, -5, 90, 10), 0, 200,
          "The shelter door, heavy steel. Behind it, boxes nobody has opened since the move.", mat="metal")
    fp = _fp(A, left, None, 180, 40)                                    # TV console and the set above it
    if _put(D, "TVConsole", [_slab(fp, 0, 50, "wood"), _slab(_seg(_strip(fp, left, 6), left, 0.17, 0.83), 70, 135, "dark"),
                             _slab(_strip(_seg(_strip(fp, left, 7), left, 0.19, 0.81), OPP[left], 1), 73, 132, "screen")]):
        glow = D.lamp("TVGlow", (*_c(fp), 100), 7500, 1.5, 300)
        D.motion("TVFlicker", "flicker", (*_c(fp), 140), light=glow, rate=40)
    fp = _fp(A, right, _near(entry, 35), 200, 90)
    _put(D, "Sofa", _sofa(fp, right) + [_slab(_seg(_strip(fp, right, 25), right, 0.25, 0.75), 215, 245, "white")])
    _one(D, "ShoeCabinet", _fp(A, entry, 2, 100, 35), 0, 100, "wood")
    _put(D, "Cabinet", _shelf(D, _fp(A, entry, -2, 80, 30), entry, 180, 4, "wood"))
    x, y = _c(_fp(A, right, _far(entry, 2), 200, 160))                  # dining set in the far corner
    _put(D, "Dining", _dining(x, y, right, 120, 80, 2))
    _one(D, "Clock", _fp(A, entry, 110, 30, 4), 200, 230, "white", "cylinder")
    x, y = _c(_fp(A, back, 300, 40, 40))                               # standing fan between the altar and the shelter
    _put(D, "StandFan", _pole(x, y, 110, (*_sz(back, 40, 14), 40, "white"), r=4) + [_slab(_sq(x, y, 40, 40), 0, 4, "dark", "cylinder")])
    fp = _fp(A, left, _far(entry, 5), 45, 45)
    _put(D, "Plant", [_slab(fp, 0, 40, "brick", "cylinder"), _slab(_inset(fp, 3), 40, 110, "green", "cylinder")])
    _one(D, "Cat", _fp(A, left, _far(entry, 60), 25, 45, 5), 0, 18, "fabric", "cylinder")
    _fan(D, *A.centre(), A.h - 35)
    return _done(D)


# Fab models (docs/third-party-assets.md, Modern Kitchen Clutter Pack): fitted into the box they replace (chapter_kit mesh)
_KIT = "/Game/ModernKitchenClutterPack"
FAB_POT = f"{_KIT}/Mesh/GameReady/KitchenClutter_Pot_01"
FAB_BOWL = f"{_KIT}/Mesh/GameReady/KitchenClutter_Bowl_Large"
FAB_MUG = f"{_KIT}/Mesh/GameReady/KitchenClutter_Mug"


def dress_hdb_kitchen(ch, area, seed=0, **opts):
    """A1 HDB kitchen: counter 0.6 deep x 0.88 high with sink and gas hob, wall cabinets, fridge at the end,
    washing machine and laundry at the back (the yard side), cool LED batten."""
    D = _begin(ch, area, "hdb_kitchen", seed, opts, 40.0)
    A = D.area
    entry, back, run, other = _sides(A, opts)
    _look(D, "Fridge", _fp(A, run, _near(entry, 5), 70, 64), 0, 180,
          "Magnets holding a clinic card, a takeaway menu, a drawing gone yellow.", mat="white",
          dress=[_slab(_inset(_fp(A, run, _near(entry, 5), 70, 64), 5), 180, 182, "white")])
    t = 5
    for kind, w in (("Worktop", 60), ("Sink", 80), ("Worktop", 60), ("Hob", 70), ("Worktop", 60)):
        if t + w > _len(A, run) - 80:
            break
        fp = _fp(A, run, _far(entry, t), w, 60)
        parts = _counter(fp) + ([_slab(_strip(fp, run, 45), 165, 195, "metal")] if kind == "Hob"
                                else [_slab(_strip(fp, run, 35), 150, 215, "white")])
        if kind == "Sink":
            parts += [_slab(_inset(fp, 10), 88, 89, "dark"), _slab(_dot(_strip(fp, run, 10), run, 0.5, 4), 88, 112, "metal", "cylinder")]
        if kind == "Hob":
            parts += [_slab(_dot(fp, run, a, 20), 88, 90, "dark", "cylinder") for a in (0.27, 0.73)]
            parts.append(_slab(_dot(fp, run, 0.27, 26), 90, 112, "metal", FAB_POT))          # a pot on the near ring
        if kind == "Worktop" and t == 5:                                                     # the first worktop: a bowl and a mug
            parts += [_slab(_dot(fp, run, 0.3, 24), 88, 98, "white", FAB_BOWL), _slab(_dot(fp, run, 0.75, 11), 88, 99, "white", FAB_MUG)]
        _put(D, kind, parts)
        t += w + GAP + 1
    if _len(A, entry) >= 220:                                           # galley: a second run opposite
        fp = _fp(A, other, _far(entry, 5), 70, 60)
        _look(D, "RiceCooker", _dot(fp, other, 0.5, 28), 88, 113, "The rice cooker's light is on warm. The pot is half full.",
              mat="white", shape="cylinder", dress=_counter(fp))
        fp = _fp(A, other, _far(entry, 160), 70, 60)
        _look(D, "DishRack", _dot(fp, other, 0.5, 34), 88, 110, "Two cups upturned on the rack, one with a chipped rim.",
              mat="metal", dress=_counter(fp))
        _put(D, "Worktop", _counter(_fp(A, other, _far(entry, 82), 70, 60)))
        _one(D, "Stool", _fp(A, other, _near(entry, 40), 34, 34), 0, 45, "red", "cylinder")
    if not any("wash" in n.lower() for n in (*ch.props, *ch.things)):  # the story's own washer wins
        _one(D, "Washer", _fp(A, back, None, 60, 60), 0, 85, "white")
    _one(D, "PedalBin", _fp(A, other, _near(entry, 90), 28, 28), 0, 45, "metal", "cylinder")
    x, y = _c(_fp(A, run, None, 0, 0, 90))
    _tube(D, x, y, A.h - 6, _axis(other), k=6000, i=4.0)
    x, y = _c(_fp(A, back, None, 0, 0, 25))
    D.motion("Laundry", "sway", (x, y, 185), size=(60, 2, 70) if back in "NS" else (2, 60, 70), mat="blue")
    return _done(D)


def dress_hdb_bathroom(ch, area, seed=0, **opts):
    """A1 HDB bathroom (no bathtub): shower set with mixer, wash basin, pedestal WC, floor trap, a pail.
    The room size is an estimate (about 1.7 x 2.4)."""
    D = _begin(ch, area, "hdb_bathroom", seed, opts, 25.0)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    fp = _fp(A, left, _far(entry, 12), 50, 42)
    basin = [_slab(_strip(fp, left, 12), 0, 80, "white"), _slab(fp, 80, 88, "white"),
             _slab(_seg(_strip(fp, left, 2), left, 0, 1), 110, 170, "glass")]
    _look(D, "Toothbrushes", _dot(_strip(fp, left, 10), left, 0.2, 8), 88, 100,
          "Two toothbrushes in one cup. The paste squeezed from the middle.", mat="blue", dress=basin) or _put(D, "Basin", basin)
    _look(D, "RollHolder", _fp(A, right, _far(entry, 70), 14, 12), 65, 78,
          "The toilet roll is down to its last few sheets. A new one waits on the cistern.", mat="white")
    _one(D, "Pail", _fp(A, back, 45, 32, 32, 10), 0, 34, "red", "cylinder")
    fp = _fp(A, back, 80, 40, 12)                                       # shower set: mixer, riser rail, head
    _put(D, "Shower", [_slab(_dot(fp, back, 0.5, 12), 95, 110, "metal"), _slab(_dot(_strip(fp, back, 4), back, 0.5, 3), 110, 200, "metal"),
                       _slab(_dot(fp, back, 0.5, 12), 200, 204, "metal", "cylinder")])
    _one(D, "FloorTrap", _fp(A, back, None, 15, 15, 40), 0, 1, "metal")
    fp = _fp(A, right, _far(entry, 20), 40, 70)
    _put(D, "WC", [_slab(_strip(fp, right, 18), 0, 78, "white"), _slab(_inset(_strip(fp, OPP[right], 55), 2), 0, 40, "white", "cylinder")])
    _one(D, "Bidet", _fp(A, right, _far(entry, 2), 10, 6), 45, 60, "metal")
    _one(D, "TowelRail", _fp(A, left, _near(entry, 5), 50, 8), 150, 154, "metal")
    fp = _fp(A, left, _far(entry, 90), 40, 12)
    _put(D, "Shelf", [_slab(fp, 160, 162, "white"), _slab(_seg(fp, left, 0.1, 0.35), 162, 180, "blue"),
                      _slab(_seg(fp, left, 0.5, 0.65), 162, 176, "white", "cylinder")])
    _one(D, "Vent", _fp(A, right, _near(entry, 20), 30, 3), A.h - 45, A.h - 15, "white")
    _one(D, "Squeegee", _fp(A, right, _near(entry, 5), 8, 8), 0, 110, "green")
    _one(D, "Basket", _fp(A, right, _near(entry, 60), 40, 18), 0, 50, "blue")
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
    fp = _fp(A, left, _far(entry, 5), 180, 60)
    _look(D, "Wardrobe", fp, 0, 210, "The wardrobe door won't sit flush. A sleeve is caught in it.", mat="wood",
          dress=[_slab(_inset(fp, 8), 210, 245, "blue")])
    fp = _fp(A, left, _near(entry, 5), 100, 45)
    x, y = _c(_fp(A, left, _near(entry, 5), 100, 36, 47))
    _look(D, "AlarmClock", _dot(_strip(fp, left, 20), left, 0.7, 12), 75, 85, "The alarm clock is still set for six.", mat="dark",
          dress=[_slab(fp, 0, 75, "wood"), _slab(_seg(_strip(fp, left, 3), left, 0.2, 0.8), 95, 165, "glass")] + _stool(x, y, r=18, mat="fabric"))
    fp = _fp(A, right, _near(entry, 40), 110, 45)
    _look(D, "Uniform", _seg(_strip(fp, right, 3), right, 0.15, 0.6), 95, 160,
          "A school uniform pegged on the rack, the collar still damp.", mat="white",
          dress=[_slab(_strip(fp, TURN[right], 3), 0, 165, "metal"), _slab(_strip(fp, OPP[TURN[right]], 3), 0, 165, "metal"),
                 _slab(_strip(fp, right, 3), 162, 165, "metal")])
    L = _len(A, back)
    for w, t in ((153, (L - 153) / 2), (107, L - 112), (107, 5)):        # a queen across the back wall, or a single in a corner
        fp = _fp(A, back, t, w, 200)
        if _put(D, "Bed", [_slab(fp, 0, 30, "wood"), _slab(_inset(fp, 3), 30, 55, "white"), _slab(_strip(fp, back, 6), 0, 110, "wood"),
                           _slab(_seg(_strip(fp, back, 40), back, 0.1, 0.9), 55, 65, "white"),
                           _slab(_seg(_strip(fp, back, 25), back, 0.2, 0.8), 210, 240, "white")]):
            break
    for tb in (t - 50, t + w + 5):                                       # a bedside table on a free side
        if _one(D, "Bedside", _fp(A, back, tb, 45, 40), 0, 55, "wood"):
            D.lamp("BedsideLamp", (*_c(_fp(A, back, tb, 45, 40)), 80), 2700, 1.2, 250)
            break
    fp = _fp(A, right, _near(entry, 60), 44, 44, 50)                   # a chair with the week's clothes on it
    _put(D, "ClothesChair", _chair(*_c(fp), left, "wood") + [_slab(_inset(fp, 4), 45, 60, "fabric")])
    _one(D, "CeilingLight", _fp(A, back, None, 40, 40, 100), A.h - 5, A.h, "lamp", "cylinder")
    x, y = _c(_fp(A, left, _near(entry, 120), 40, 40))
    _put(D, "StandFan", _pole(x, y, 110, (*_sz(left, 14, 40), 40, "white"), r=4) + [_slab(_sq(x, y, 40, 40), 0, 4, "dark", "cylinder")])
    _one(D, "LaundryBasket", _fp(A, entry, -5, 45, 35), 0, 55, "blue")
    _one(D, "Mirror", _fp(A, entry, -52, 40, 5), 0, 150, "glass")
    _one(D, "Bin", _fp(A, entry, 60, 25, 25), 0, 35, "white", "cylinder")
    _one(D, "Clock", _fp(A, entry, 20, 28, 4), 200, 228, "white", "cylinder")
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
        fp = _fp(A, units, t, 100, 18)
        door = [_slab(_seg(_strip(fp, units, 4), units, 0.05, 0.95), 0, 210, "wood"),
                _slab(_strip(fp, OPP[units], 4), 0, 210, "metal"), _slab(_seg(_strip(fp, OPP[units], 1), units, 0.8, 0.92), 160, 168, "paper")]
        if i == 1:
            _look(D, "Couplet", _strip(_seg(fp, units, 0.0, 0.12), OPP[units], 2), 100, 180,
                  "A red paper couplet by the gate, bleached pink on the side that gets the sun.", mat="red", dress=door)
        else:
            _put(D, "Unit", door)
        fp = _fp(A, units, t + 110, 90, 30)                             # shoe rack beside the gate
        rack = [_slab(fp, 0, 2, "metal"), _slab(fp, 40, 42, "metal"), _slab(fp, 78, 80, "metal"),
                _slab(_seg(fp, units, 0.05, 0.45), 2, 12, "dark"), _slab(_seg(fp, units, 0.55, 0.9), 42, 52, "blue")]
        if i == 0:
            _look(D, "SmallShoes", _seg(fp, units, 0.55, 0.75), 2, 10, "One pair on the rack much smaller than the rest, the velcro worn grey.",
                  mat="red", dress=rack)
        else:
            _put(D, "ShoeRack", rack)
    for i, t in enumerate(range(200, int(L) - 100, 450)):                # pots on the parapet ledge
        fp = _fp(A, parapet, t, 30, 25, 4)
        pot = [_slab(fp, 100, 120, "brick", "cylinder"), _slab(_inset(fp, 2), 120, 150, "green", "cylinder")]
        if i == 1:
            _look(D, "Plant", fp, 100, 120, "Money plant on the ledge, its leaves gone soft and yellow at the edges.",
                  mat="brick", shape="cylinder", dress=pot[1:])
        else:
            _put(D, "Pot", pot)
    end = next((s for s in ends if not busy[s]), ends[0])                # lifts at an end wall without a doorway
    fp = _fp(A, end, None, min(210, _len(A, end) - 10), 12)            # one lift door, or two where the wall allows
    doors = ((0, 0.45), (0.55, 1)) if _len(A, end) >= 220 else ((0, 0.62),)
    _put(D, "Lifts", [_slab(_seg(fp, end, a, b), 0, 210, "metal") for a, b in doors]
         + [_slab(_seg(fp, end, 0.7, 0.8) if len(doors) == 1 else _seg(fp, end, 0.47, 0.53), 105, 125, "dark"),
            _slab(_seg(fp, end, 0.1, 0.35), 220, 235, "screen")])
    _look(D, "LiftCert", _fp(A, OPP[end], 20, 30, 2) if busy[OPP[end]] == 0 else _fp(A, units, -40, 30, 2), 130, 170,
          "The lift's inspection certificate, signed in a hand too neat to read.")
    _one(D, "HoseReel", _fp(A, units, -110, 70, 20), 80, 150, "red")
    _one(D, "Riser", _fp(A, units, 600, 60, 3), 0, 190, "metal")
    fp = _fp(A, units, 1000, 70, 14, 40)
    _put(D, "Bicycle", [_slab(_seg(fp, units, 0, 0.35), 0, 45, "dark"), _slab(_seg(fp, units, 0.65, 1), 0, 45, "dark"),
                        _slab(_strip(_seg(fp, units, 0.1, 0.9), units, 4), 40, 60, "red")])
    for i, t in enumerate(range(300, int(L) - 100, 700)):
        x, y = _c(_fp(A, units, t, 0, 0, 50))
        _tube(D, x, y, A.h - 6, _axis(units), k=5500, i=3.0, r=500, flicker=(i == 1))
    _walk(D, _band(A, parapet, 45, 0.2, 0.7), body="quinn", speed=50, pause=8)
    _walk(D, _band(A, units, 70, 0.9, 0.3), body="manny", speed=110, pause=2)
    return _done(D)


def dress_void_deck(ch, area, seed=0, **opts):
    """A3 void deck: columns on a 7 m grid along the edges, letterbox bank about 5 x 1.8, stone table 0.9
    with four stools, bicycle rack, notice board, vending machine, rat-bait box, LED battens on columns."""
    D = _begin(ch, area, "void_deck", seed, opts)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    H = min(A.h, 320)
    fp = _fp(A, back, None, 500, 40)
    bank = [_slab(fp, 0, 180, "metal")] + [_slab(_strip(_seg(fp, back, 0, 1), OPP[back], 1), z, z + 1, "dark") for z in (36, 72, 108, 144)]
    _look(D, "Letterbox", _strip(_dot(fp, back, 0.3, 26), OPP[back], 6), 112, 136,
          "One letterbox so full of flyers its flap won't close.", dress=bank) or _put(D, "Letterboxes", bank)
    fp = _fp(A, entry, 60, 120, 8, 30)
    _look(D, "Notice", fp, 100, 190, "A notice about feeding pigeons, the corners curling under the glass.",
          dress=[_slab(_strip(fp, TURN[entry], 5), 0, 100, "metal"), _slab(_strip(fp, OPP[TURN[entry]], 5), 0, 100, "metal")]) or \
        _look(D, "Notice", _fp(A, entry, -60, 120, 8, 30), 100, 190, "A notice about feeding pigeons, the corners curling under the glass.")
    fp = _fp(A, right, None, 320, 60)                                   # bicycle rack, one bike long abandoned
    rack = [_slab(_seg(_strip(fp, right, 6), right, 0, 1), 0, 70, "metal")]
    rack += [_slab(_seg(_strip(fp, right, 50), right, a, a + 0.03), 0, 70, "metal") for a in (0.1, 0.4, 0.7)]
    _look(D, "OldBicycle", _seg(_strip(fp, OPP[right], 40), right, 0.18, 0.32), 0, 95,
          "A bicycle chained to the rack, both tyres flat, the chain rusted to the frame.", mat="dark", dress=rack) or \
        _put(D, "BikeRack", rack)
    L = _len(A, left)
    for side in (left, right):                                          # columns along the two side edges
        for i, t in enumerate(range(0, int(_len(A, side)) - 59, 700)):
            fp = _fp(A, side, t, 60, 60)
            parts = [_slab(fp, 0, H, "white"), _slab(fp, 0, 30, "concrete"), _slab(_strip(fp, OPP[side], 2), 250, 254, "lamp")]
            if i == 1:
                parts.append(_slab(_seg(_strip(fp, OPP[side], 3), side, 0.2, 0.8), 120, 170, "green"))   # defibrillator
            if _put(D, "Column", parts):
                x, y = _c(_fp(A, side, t, 60, 0, 70))
                D.lamp("ColumnLight", (x, y, 245), 5500, 30.0, 900)  # about 5 lx below: void decks outshine the street
    x, y = _c(_fp(A, left, None, 200, 200, 120))                       # stone chess table and four stools
    _put(D, "ChessTable", _table(x, y, 90, 90, 75, "concrete", "cylinder", "concrete") + _ring(x, y, 4, 72, _stool))
    _put(D, "Vending", [_slab(_fp(A, back, 40, 100, 80), 0, 183, "red"),
                        _slab(_strip(_seg(_fp(A, back, 40, 100, 80), back, 0.1, 0.6), OPP[back], 1), 90, 170, "screen")])
    _one(D, "RatBait", _fp(A, left, 70, 25, 20, 2), 0, 15, "dark")
    for t in (-40, 230):
        fp = _fp(A, back, t, 180, 45)
        _put(D, "Bench", [_slab(fp, 40, 45, "wood"), _slab(_seg(fp, back, 0.05, 0.12), 0, 40, "metal"),
                          _slab(_seg(fp, back, 0.88, 0.95), 0, 40, "metal")])
    _one(D, "Bin", _fp(A, entry, -250, 50, 50, 20), 0, 90, "green", "cylinder")
    fp = _fp(A, right, -300, 60, 240, 120)                              # chalk hopscotch
    _put(D, "Hopscotch", [_slab(_seg(fp, right, a, a + 0.16), 0, 0.5, "white") for a in (0.0, 0.2, 0.4, 0.6, 0.8)])
    _one(D, "CCTV", _fp(A, entry, 2, 20, 20), 280, 295, "dark", "cylinder")
    cx, cy = A.centre()
    _birds(D, [(cx - A.w * 0.25, cy + A.d * 0.2), (cx + A.w * 0.22, cy - A.d * 0.18), (cx + A.w * 0.3, cy + A.d * 0.25)])
    x, y = _c(_fp(A, left, None, 0, 0, 240))
    _walk(D, [(x, y), _c(_fp(A, left, L * 0.3, 0, 0, 240))], body="manny", speed=40, pause=12)
    _walk(D, _band(A, back, 140, 0.2, 0.8) + _band(A, right, 150, 0.7, 0.3), body="quinn", speed=75)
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
    altar = [_slab(fp, 0, 2, "green"), _slab(_strip(fp, back, 15), 0, 260, "white"), _slab(_inset(coffin, 15), 2, 85, "wood"),
             _slab(table, 2, 82, "white"), _slab(_dot(table, back, 0.15, 7), 82, 112, "white", "cylinder"),
             _slab(_dot(table, back, 0.85, 7), 82, 112, "white", "cylinder"), _slab(_dot(table, back, 0.3, 10), 82, 92, "orange", "cylinder"),
             _slab(_dot(table, back, 0.7, 10), 82, 92, "orange", "cylinder"), _slab(_dot(table, back, 0.5, 16), 82, 96, "gold", "cylinder")]
    if _look(D, "Portrait", _strip(_seg(_strip(table, back, 6), back, 0.4, 0.6), back, 4), 96, 156,
             "The portrait is from years ago. The collar is a style nobody wears now.", dress=altar):
        D.lamp("Candles", (*_c(table), 120), 1800, 1.5, 300)
    fp = _fp(A, left, _near(entry, 140), 180, 60)
    _look(D, "CondolenceBook", _dot(fp, left, 0.35, 28), 75, 78, "The condolence book: names in different pens, some in English, some not.",
          dress=[_slab(fp, 0, 75, "white"), _slab(_dot(fp, left, 0.75, 30), 75, 105, "red")] + _chair(*_c(_fp(A, left, _near(entry, 160), 44, 44, 85)), left, "red"))
    x, y = _c(_fp(A, right, _near(entry, 160), 200, 200, 10))
    _look(D, "Mahjong", _sq(x, y, 70, 70), 75, 78, "A mahjong hand left face down mid-game, the tea beside it gone cold.",
          mat="green", dress=_table(x, y, 90, 90, 75, "wood") + _ring(x, y, 4, 68, _chair, a0=0, mat="red"))
    for side in (left, right):                                          # round tables down both sides
        for t in range(380, int(_len(A, side)) - 120, 270):
            x, y = _c(_fp(A, side, _far(entry, t), 240, 240, 5))
            _put(D, "RoundTable", _table(x, y, 130, 130, 75, "white", "cylinder") + _ring(x, y, 6, 95, _chair, mat="red"))
    for side, t in ((left, 20), (right, 20), (left, 120), (right, 120)):
        fp = _fp(A, side, _far(entry, t), 70, 40)
        _put(D, "Wreath", [_slab(_dot(fp, side, 0.5, 6), 0, 120, "metal"), _slab(_seg(_strip(fp, side, 8), side, 0, 1), 120, 185, "white"),
                           _slab(_seg(_strip(fp, side, 10), side, 0.3, 0.7), 140, 150, "red")])
    for t in (-30, 30):
        fp = _fp(A, entry, t, 60, 60, 120)
        if _put(D, "JossBin", [_slab(fp, 0, 80, "metal", "cylinder"), _slab(_inset(fp, 6), 80, 81, "dark", "cylinder")]):
            _put(D, "PaperHouse", [_slab(_fp(A, entry, t * 3, 60, 50, 120), 0, 70, "paper"), _slab(_inset(_fp(A, entry, t * 3, 60, 50, 120), 5), 70, 95, "red")])
            break
    fp = _fp(A, left, _far(entry, 350), 180, 60)
    _put(D, "Snacks", [_slab(fp, 0, 75, "white")] + [_slab(_dot(fp, left, a, 18), 75, 90, m) for a, m in ((0.2, "orange"), (0.5, "paper"), (0.8, "blue"))])
    for side in (left, right):
        x, y = _c(_fp(A, side, _far(entry, 340), 40, 40, 2))
        _put(D, "StandFan", _pole(x, y, 115, (*_sz(side, 40, 14), 40, "white"), r=4) + [_slab(_sq(x, y, 40, 40), 0, 4, "dark", "cylinder")])
        for i, t in enumerate((0.3, 0.7)):
            x, y = _c(_fp(A, side, _len(A, side) * t, 0, 0, 200))
            _tube(D, x, y, 262, _axis(side), k=5200, i=4.0, r=700, flicker=(side == left and i == 1))
            _fan(D, x, y, 240, span=90, rate=150)
    _walk(D, _band(A, left, 300, 0.35, 0.65), body="quinn", speed=45, pause=10)
    _walk(D, _band(A, right, 300, 0.6, 0.3), body="manny", speed=60, pause=6)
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
    stage = [_slab(fp, 0, 130, "dark"), _slab(_strip(fp, OPP[back], 2), 0, 130, "red"),
             _slab(_seg(_strip(fp, back, 25), back, 0.1, 0.9), 130, 530, "screen")]
    stage += [_slab(_strip(_strip(fp, s, 30), e, 30), 0, 650, "metal") for s in (back, OPP[back]) for e in (TURN[back], OPP[TURN[back]])]
    stage += [_slab(front, 620, 650, "metal"), _slab(_strip(fp, back, 30), 620, 650, "metal"),
              _slab(_seg(_strip(front, OPP[back], 3), back, 0.1, 0.9), 520, 610, "red")]
    stage += [_slab(_dot(front, back, a, 30), 590, 615, "ledpink" if k % 2 else "ledblue") for k, a in enumerate((0.15, 0.32, 0.5, 0.68, 0.85))]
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
            D.motion("Strobe", "flicker", (x, y, 590), light=name, rate=8)
    if placed:
        for a in (0.05, 0.95):
            x, y = _c(_seg(front, back, a, a))
            D.motion("Banner", "sway", (x, y, 470), size=(40, 2, 120) if back in "NS" else (2, 40, 120), mat="red", rate=6)
    for k, s in enumerate((TURN[back], OPP[TURN[back]])):               # speaker stacks beside the deck
        fp = _strip(_fp(A, back, None, sw + 300, 160, 60), s, 130)
        _put(D, "Speakers", [_slab(fp, 0, 250, "metal"), _slab(_inset(fp, 10), 250, 400, "dark")])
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
                _look(D, "FrontRow", (*seats[0][0][0][:2], *seats[0][0][1][:2]), 0, 45,
                      "The front row is set out like the others. Nobody sits in it.", mat="red",
                      dress=[p for s in seats[1:] for p in s] + [seats[0][1]])
            else:
                _put(D, "Chairs", parts)
    fp = _fp(A, left, _far(entry, 30 + 720), 150, 60, 40)
    _look(D, "Offerings", fp, 0, 80, "Oranges stacked on the offering table, the incense burnt to red stubs.", mat="red",
          dress=[_slab(_dot(fp, left, a, 14), 80, 92, "orange", "cylinder") for a in (0.2, 0.35, 0.5)] + [_slab(_dot(fp, left, 0.8, 16), 80, 96, "gold", "cylinder")])
    fp = _fp(A, right, _far(entry, 5), 180, 90, 5)
    _look(D, "Generator", fp, 0, 120, "The generator thrums. A cable runs from it under a rubber mat.", mat="green",
          dress=[_slab(_fp(A, back, 5 if right in "WS" else -5, (A.w if back in "NS" else A.d) * 0.25, 12, 5), 0, 2, "dark")])
    _put(D, "Organiser", _table(*_c(_fp(A, right, _far(entry, 30 + 740), 150, 70, 60)), *_sz(right, 150, 70), 75, "white")
         + _chair(*_c(_fp(A, right, _far(entry, 30 + 740), 44, 44, 5)), OPP[right], "red"))
    fp = _fp(A, entry, _len(A, entry) * 0.62, 300, 300, 250)            # mixing desk under a canopy
    _put(D, "MixingDesk", [_slab(_inset(fp, 75), 0, 90, "dark"), _slab(fp, 230, 238, "blue")]
         + [_slab(_strip(_strip(fp, s, 6), e, 6), 0, 230, "metal") for s in (entry, back) for e in (left, right)])
    _walk(D, _band(A, left, 130, 0.2, 0.6), body="quinn", speed=60, pause=6)
    _walk(D, _band(A, right, 130, 0.25, 0.55), body="manny", speed=70, pause=5)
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
        _put(D, "Kerb", [_slab(fp, 0, 15, "concrete"), _slab(_strip(fp, road, 10), 0, 16, "yellow")]
             + [_slab(_dot(_strip(fp, OPP[road], 8), road, a, 6), 15, 15.5, "dark") for a in (0.25, 0.75)])
    sl = min(1500, L - 400)
    t0 = (L - sl) / 2
    for b in range(3):                                                  # the shelter in three bays
        fp = _fp(A, road, t0 + b * sl / 3, sl / 3 - GAP - 1, 250, 430)
        bay = [_slab(fp, 0, 285, "metal", facing(FAB_SHELTER, OPP[road], SHELTER_TURN))]   # Fab: one shelter per bay
        if b == 1:
            bay.append(_slab(_seg(_strip(fp, road, 8), road, 0.3, 0.6), 228, 258, "screen"))
        if b == 2:
            panel = _strip(_strip(fp, OPP[TURN[road]], 130), OPP[road], 24)
            bay.append(_slab(panel, 30, 230, "lamp"))
            _look(D, "Poster", _strip(_seg(panel, road, 0.3, 0.7), road, 2), 140, 180,
                  "The poster in the ad panel has come loose at one corner.", dress=bay)
        else:
            _put(D, "Shelter", bay)
    x, y = _c(_fp(A, road, t0 + sl + 120, 12, 12, 400))
    _look(D, "RouteTile", _sq(x, y, *_sz(road, 40, 4)), 140, 175, "A route tile for a service that stopped running some time back.",
          mat="green", dress=_pole(x, y, 300, (40, 40, 4, "metal"), r=10) + [_slab(_sq(x, y, 40, 4), 100, 140, "green")])
    fp = _fp(A, road, t0 - 150, 90, 15, 640)
    _look(D, "InfoBoard", fp, 90, 190, "The timetable behind the scratched case has faded to the colour of weak tea.",
          dress=[_slab(_strip(fp, side, 6), 0, 90, "metal"), _slab(_strip(fp, OPP[side], 6), 0, 90, "metal")])
    for t in (t0 - 60, t0 + sl + 40):                                   # bollards at the shelter ends
        x, y = _c(_fp(A, road, t, 15, 15, 420))
        _put(D, "Bollard", [_slab(_sq(x, y, 15, 15), 0, 90, "concrete", "cylinder"), _slab(_sq(x, y, 16, 16), 70, 78, "yellow", "cylinder")])
    for t in (t0 - 260, t0 + sl + 300):                                 # tactile strip at the ramp
        _one(D, "Tactile", _fp(A, road, t, 120, 60, 382), 0, 1, "yellow")
    x, y = _c(_fp(A, road, t0 + sl + 400, 20, 20, 395))
    if _put(D, "StreetLamp", _pole(x, y, 900, (*_sz(road, 60, 25), 15, "sodium"), r=18)):
        D.lamp("StreetLight", (x, y, 880), 2200, 80.0, 1500)  # about 1 lx at the kerb, room level: exposure is fixed
    _one(D, "Bin", _fp(A, road, t0 - 120, 45, 45, 420), 0, 90, "green", "cylinder")
    x, y = _c(_fp(A, road, None, 0, 0, 550))
    if A.x0 <= x <= A.x1 and A.y0 <= y <= A.y1:                         # under the shelter roof, when the area holds the shelter
        D.lamp("ShelterLight", (x, y, 262), 5000, 10.0, 600)
    if bus_lane:
        _pass(D, "bus", road, 175, 150, sign=KEEP_LEFT[OPP[road]], extra=1400, period=16.0, gap=40.0, dwell=10.0)
    _birds(D, [_c(_fp(A, road, t0 - 300, 0, 0, 500)), _c(_fp(A, road, t0 + sl + 250, 0, 0, 460))], size=(30, 14, 20))
    _walk(D, [_c(_fp(A, road, t0 + sl * f, 0, 0, 400)) for f in (0.1, 0.45)], body="quinn", speed=50, pause=9)
    _walk(D, [_c(_fp(A, road, t0 + sl * f, 0, 0, 720)) for f in (0.6, 0.95)], body="manny", speed=60, pause=7)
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
    _look(D, "SwitchBox", fp, 0, 140, "A tag sprayed on the switch box, painted over in a grey that doesn't match.", mat="green")
    for t in range(150, int(L) - 300, 600):                            # dashed centre line
        _one(D, "LaneMark", _fp(A, road, t, 300, 12, 344), 0, 0.5, "white")
    for t in range(0, int(L), 600):
        fp = _fp(A, road, t, min(598, L - t), 60, 700)
        _put(D, "Kerb", [_slab(_strip(fp, road, 40), 0, 2, "metal"), _slab(_strip(fp, OPP[road], 20), 0, 15, "concrete")])
    for i, t in enumerate(range(200, int(L) - 100, 800)):              # trees in the verge, lamps between
        x, y = _c(_fp(A, road, t, 30, 30, 800))
        _put(D, "Tree", [_slab(_sq(x, y, 30, 30), 0, 320, "wood", "cylinder"), _slab(_sq(x, y, 320, 320), 320, 560, "green", "cylinder"),
                         _slab(_sq(x, y, 110, 110), 0, 3, "green")])
        if i % 2 == 0:
            x, y = _c(_fp(A, road, t + 400, 18, 18, 760))
            if _put(D, "StreetLamp", _pole(x, y, 900, (*_sz(road, 60, 25), 15, "sodium"), r=18)):
                D.lamp("StreetLight", (x, y, 880), 2400, 80.0, 1500)
    for t in (L * 0.45, L * 0.45 + 150, L * 0.45 + 300):
        x, y = _c(_fp(A, road, t, 15, 15, 740))
        _put(D, "Bollard", [_slab(_sq(x, y, 15, 15), 0, 90, "concrete", "cylinder"), _slab(_sq(x, y, 16, 16), 70, 78, "yellow", "cylinder")])
    _one(D, "Bin", _fp(A, road, L * 0.55, 45, 45, 760), 0, 90, "green", "cylinder")
    fp = _fp(A, road, L * 0.12, 150, 20, 1000)
    _put(D, "BlockSign", [_slab(fp, 60, 160, "white"), _slab(_seg(fp, road, 0.05, 0.12), 0, 60, "metal"), _slab(_seg(fp, road, 0.88, 0.95), 0, 60, "metal")])
    fp = _fp(A, road, L * 0.85, 190, 70, 770)
    _put(D, "Motorcycle", [_slab(_inset(fp, 10), 25, 80, "dark"), _slab(_seg(_inset(fp, 20), road, 0.4, 0.75), 80, 90, "fabric")])
    if far:
        _pass(D, "car", road, 175, 72, sign=KEEP_LEFT[road], period=7.0, gap=11.0)
        _pass(D, "bus", road, 175, 150, sign=KEEP_LEFT[road], period=9.0, gap=70.0, phase=20.0, extra=1800)
    if near:
        _pass(D, "car", road, 525, 72, sign=KEEP_LEFT[OPP[road]], period=6.5, gap=17.0, phase=4.0)
    _birds(D, [_c(_fp(A, road, L * f, 0, 0, 840)) for f in (0.2, 0.62)])
    _walk(D, _band(A, road, 880, 0.1, 0.5), body="quinn", speed=70, pause=3)
    _walk(D, _band(A, road, 940, 0.9, 0.55), body="manny", speed=85, pause=2)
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
          dress=[_slab(_strip(fp, TURN[rows[0]], 10), 0, 0.5, "white"), _slab(_seg(_strip(fp, rows[0], 60), rows[0], 0.12, 0.88), 0, 12, "concrete")])
    fp = _fp(A, rows[1], _len(A, rows[1]) * 0.6, 240, 480)
    car = _seg(_strip(fp, rows[1], 450), rows[1], 0.13, 0.87)
    _look(D, "CouponCar", car, 20, 140, "A parking coupon on the dashboard, its tabs torn for a day long past.", mat="blue",
          dress=[_slab(_strip(fp, TURN[rows[1]], 10), 0, 0.5, "white")])
    for row in rows:                                                    # lots, a column after every three
        t, k = 120, 0
        while t + 240 < _len(A, row) - 120:
            fp = _fp(A, row, t, 240 - GAP - 1, 480)
            lot = [_slab(_strip(fp, TURN[row], 10), 0, 0.5, "white"), _slab(_seg(_strip(fp, row, 60), row, 0.12, 0.88), 0, 12, "concrete"),
                   _slab(_dot(_strip(fp, OPP[row], 40), row, 0.5, 30), 0, 0.5, "white")]
            if D.rng.random() < 0.6:
                body = _seg(_strip(fp, row, 450), row, 0.13, 0.87)
                col = D.rng.choice(("dark", "white", "red", "blue", "metal"))
                lot += [_slab(body, 20, 85, col), _slab(_inset(_seg(body, row, 0.25, 0.75), 6), 85, 140, "glass")]
            _put(D, "Lot", lot)
            t, k = t + 240, k + 1
            if k % 3 == 0:
                fp = _fp(A, row, t, 60, 60)
                if _put(D, "Column", [_slab(fp, 0, A.h if A.is_room else 300, "concrete"), _slab(fp, 100, 130, "yellow")]):
                    x, y = _c(_fp(A, row, t, 60, 0, 70))
                    D.lamp("Light", (x, y, (A.h if A.is_room else 300) - 30), 5500, 4.0 if A.is_room else 30.0, 800)
                t += 62
    ends = [s for s in "NSEW" if s not in rows]
    gate = next((s for s in ends if any(o["side"] == s for o in A.openings)), ends[0])
    fp = _fp(A, gate, None, 640, 20, 130)                              # height bar across the entry
    _put(D, "HeightBar", [_slab(_strip(fp, TURN[gate], 15), 0, 225, "metal"), _slab(_strip(fp, OPP[TURN[gate]], 15), 0, 225, "metal"),
                          _slab(_seg(fp, gate, 0, 0.5), 210, 225, "yellow"), _slab(_seg(fp, gate, 0.5, 1), 210, 225, "dark")])
    other = OPP[gate]
    fp = _fp(A, other, 520, 300, 250)
    _put(D, "Motorcycles", [_slab(_strip(fp, TURN[other], 8), 0, 0.5, "white"), _slab(_inset(_seg(fp, other, 0.1, 0.3), 15), 20, 95, "dark"),
                            _slab(_inset(_seg(fp, other, 0.43, 0.63), 15), 20, 95, "red")])
    x, y = _c(_fp(A, other, -40, 20, 20, 30))
    _put(D, "Mirror", _pole(x, y, 220, (*_sz(other, 60, 6), 60, "metal"), r=8))
    x, y = _c(_fp(A, other, 40, 20, 20, 30))
    _look(D, "CouponSign", _sq(x, y, *_sz(other, 70, 4)), 120, 180, "A coupon sign, one line corrected by hand in marker.",
          mat="white", dress=[_slab(_sq(x, y, 8, 8), 0, 120, "metal")])
    _pass(D, "car", rows[0], 480 + 150, 72, extra=800, period=9.0, gap=25.0)
    _birds(D, [_c(_fp(A, rows[1], _len(A, rows[1]) * f, 0, 0, 520)) for f in (0.3, 0.75)])
    _walk(D, [_c(_fp(A, rows[1], _len(A, rows[1]) * 0.6 + d, 0, 0, 500)) for d in (-60, 260)], body="manny", speed=40, pause=10)
    return _done(D)


# ======================= public places (A8, A9, A10, A11) =======================
def dress_hawker(ch, area, seed=0, **opts):
    """A8 hawker centre: stalls about 3.0 frontage x 3.3 deep along the back with stainless fronts and lit
    signboards, a drink stall's glass chiller, fixed tables 0.75 high with stools 1.2 apart, tray-return
    rack, HVLS fans overhead; mynas at the tables, a cleaner on her round."""
    D = _begin(ch, area, "hawker", seed, opts)
    A = D.area
    entry, back, left, right = _sides(A, opts)
    n = int((_len(A, back) - 120) // 312)
    t0 = (_len(A, back) - n * 312) / 2
    for i in range(n):                                                  # a row of stalls
        fp = _fp(A, back, t0 + i * 312, 310, 330)
        front = _strip(fp, OPP[back], 60)
        stall = [_slab(_strip(fp, TURN[back], 8), 0, 250, "white"), _slab(front, 0, 90, "metal"), _slab(_strip(front, OPP[back], 10), 240, 300, "paper"),
                 _slab(_strip(fp, back, 60), 0, 90, "metal"), _slab(_dot(_strip(fp, back, 60), back, 0.3, 40), 90, 95, "dark", "cylinder")]
        if i == n - 1:
            stall.append(_slab(_seg(_strip(_strip(fp, OPP[back], 140), back, 70), back, 0.55, 0.95), 0, 190, "glass"))
        if i == 1:
            _look(D, "PriceList", _strip(_seg(front, back, 0.35, 0.6), OPP[back], 2), 110, 170,
                  "The price list, one price covered with masking tape and inked again.", dress=stall)
        else:
            _put(D, "Stall", stall)
        x, y = _c(_strip(fp, OPP[back], 40))
        D.lamp("Signboard", (x, y, 230), 3000, 3.0, 400)
        _tube(D, *_c(_strip(fp, OPP[back], 150)), min(A.h, 500) - 10, _axis(back), k=5000, i=3.0)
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
    rack = _shelf(D, fp, entry, 170, 4, "metal", "green")
    _look(D, "TrayPoster", _seg(_strip(fp, OPP[entry], 2), entry, 0.3, 0.7), 175, 178,
          "A cartoon tray on the poster gives a thumbs up. Trays stack on the tables anyway.", dress=rack) or _put(D, "TrayRack", rack)
    _one(D, "Bin", _fp(A, entry, 40, 60, 60, 2), 0, 100, "green", "cylinder")
    H = min(A.h, 550)
    for f in (0.3, 0.7):
        x, y = _c(_fp(A, left, _len(A, left) * f, 0, 0, 300))
        _fan(D, x, y, H - 60, span=500, rate=45)
        x, y = _c(_fp(A, right, _len(A, right) * f, 0, 0, 300))
        _fan(D, x, y, H - 60, span=500, rate=45)
    _birds(D, [_c(_fp(A, left, _len(A, left) * f, 0, 0, 260)) for f in (0.35, 0.55)] + [_c(_fp(A, right, _len(A, right) * 0.45, 0, 0, 260))])
    _walk(D, _band(A, left, 260, 0.15, 0.8), body="quinn", speed=45, pause=8)
    _walk(D, _band(A, back, 420, 0.2, 0.8), body="manny", speed=85, pause=4)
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
    _look(D, "Plunger", _sq(*_c(_fp(A, longs[0], t0 + 1165 * 3 + 400, 20, 10, tr + 150)), 20, 20), 110, 135,
          "An emergency stop plunger under a flip cover, the hinge rubbed shiny.", mat="red",
          dress=[_slab(_sq(*_c(_fp(A, longs[0], t0 + 1165 * 3 + 400, 20, 10, tr + 150)), 8, 8), 0, 110, "metal")])
    fp = _fp(A, longs[1], t0 + 1165, 180, 45, tr + 160)
    _look(D, "FareCard", _strip(_seg(fp, longs[1], 0.4, 0.46), OPP[longs[1]], 6), 0, 0.5,
          "A fare card face down by the bench, a cartoon sticker peeling off the back.", mat="blue",
          dress=[_slab(_strip(fp, longs[1], 45), 42, 46, "metal"), _slab(_seg(_strip(fp, longs[1], 45), longs[1], 0.05, 0.1), 0, 42, "metal"),
                 _slab(_seg(_strip(fp, longs[1], 45), longs[1], 0.9, 0.95), 0, 42, "metal")])
    for side in longs:                                                  # screen doors, a segment per car
        for c in range(cars):
            fp = _fp(A, side, t0 + c * 2330, 2330 - GAP - 1, 70, tr)
            psd = _strip(fp, side, 10)
            seg = [_slab(psd, 0, 240, "glass"), _slab(psd, 240, 300, "metal")]
            for a in (0.125, 0.375, 0.625, 0.875):
                seg += [_slab(_seg(psd, side, a - 0.034, a - 0.031), 0, 240, "metal"), _slab(_seg(psd, side, a + 0.031, a + 0.034), 0, 240, "metal"),
                        _slab(_dot(psd, side, a, 8), 244, 250, "sodium"), _slab(_seg(_strip(fp, OPP[side], 30), side, a - 0.02, a + 0.02), 0, 0.5, "white")]
            _put(D, "ScreenDoors", seg)
    for side in longs:                                                  # columns every two cars, benches between
        for c in range(0, cars + 1, 2):
            _one(D, "Column", _fp(A, side, t0 + c * 2330 - 40, 80, 80, tr + 260), 0, A.h, "white", "cylinder")
        for c in range(1, cars, 2):
            fp = _fp(A, side, t0 + c * 2330 - 90, 180, 45, tr + 160)
            if side == longs[1] and c == 1:
                continue
            _put(D, "Bench", [_slab(fp, 42, 46, "metal"), _slab(_seg(fp, side, 0.05, 0.1), 0, 42, "metal"), _slab(_seg(fp, side, 0.9, 0.95), 0, 42, "metal")])
    end = next(s for s in "SNWE" if s not in longs)                     # Fab: a water machine and a help point at the end wall
    mid = _len(A, end) / 2
    _one(D, "Vending", _fp(A, end, mid - 90, 124, 98), 0, 236, "metal", facing(FAB_WATER, end))
    _one(D, "HelpPoint", _fp(A, end, mid + 50, 26, 20), 0, 155, "metal", facing(FAB_HELP, end))
    x, y = _c(_fp(A, longs[1], t0 + 2330 * (cars - 1) + 600, 12, 12, tr + 300))
    _look(D, "DurianSign", _sq(x, y, *_sz(longs[1], 40, 3)), 140, 180, "A no-durians sign, the fruit drawn more lovingly than it needs to be.",
          mat="white", dress=[_slab(_sq(x, y, 8, 8), 0, 140, "metal")])
    for side in longs:
        _one(D, "NextTrain", _fp(A, side, L * 0.5 - 60, 120, 10, tr + 120), min(A.h, 420) - 140, min(A.h, 420) - 100, "screen")
        for t in range(int(t0) + 700, int(L) - 300, 1400):
            D.lamp("Light", (*_c(_fp(A, side, t, 0, 0, tr + pw * 0.3)), A.h - 30), 4500, 5.0, 900)
        _one(D, "Bin", _fp(A, side, t0 + 2330 * 2 + 120, 50, 50, tr + 260), 0, 90, "metal", "cylinder")
    for k, side in enumerate(longs):                                    # trains both ways
        sign = KEEP_LEFT[side]
        for i in range(cars):
            _pass(D, "train", side, tr / 2, 180, sign=sign, extra=cars * 1165 + 1500, shift=sign * ((cars - 1) / 2 - i) * 2330,
                  period=14.0, dwell=20.0, gap=70.0, phase=30.0 * k)
    _walk(D, _band(A, longs[0], tr + 110, 0.2, 0.45), body="quinn", speed=75, pause=6)
    _walk(D, _band(A, longs[1], tr + 110, 0.75, 0.55), body="manny", speed=90, pause=4)
    _walk(D, _band(A, longs[0], tr + 330, 0.6, 0.85), body="manny", speed=55, pause=12)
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
        """A 2 m bay of niches: block, tier and column joints, a few plaques with lettering and flowers."""
        face = _strip(fp, OPP[side], 1)
        parts = [_slab(fp, 0, H, "marble")] + [_slab(face, z, z + 1, "dark") for z in range(33, int(H), 33)]
        parts += [_slab(_seg(face, side, a, a + 0.005), 0, H, "dark") for a in (1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6)]
        for j in range(k):
            a, z = (D.rng.randrange(6) + 0.5) / 6, 33 * D.rng.randrange(1, 8) + 4
            parts += [_slab(_seg(face, side, a - 0.01, a + 0.01), z + 4, z + 24, "gold"),
                      _slab(_dot(face, side, a + 0.05, 5), z, z + 10, "red" if j % 2 else "green")]
        return parts

    fp = _fp(A, longs[0], 260, 196, 40)
    _look(D, "Surnames", _strip(_seg(fp, longs[0], 0.35, 0.65), OPP[longs[0]], 2),
          140, 170, "Two plaques side by side with the same surname. One's gold is still bright.", mat="marble", dress=bay(fp, longs[0], 2))
    fp = _fp(A, longs[1], 470, 196, 40)
    _look(D, "Photo", _dot(_strip(fp, OPP[longs[1]], 2), longs[1], 0.58, 14), 150, 168,
          "An oval photo on a plaque, faded almost to the colour of the marble.", mat="paper", dress=bay(fp, longs[1], 2))
    for side in longs:
        for t in range(40, int(_len(A, side)) - 236, 200):
            _put(D, "Niches", bay(_fp(A, side, t, 196, 40), side, 3))
    ends = [s for s in "NSEW" if s not in longs]
    closed = next((s for s in ends if not any(o["side"] == s for o in A.openings)), ends[0])
    fp = _fp(A, closed, None, 120, 50)
    _put(D, "OfferingShelf", [_slab(fp, 0, 80, "metal")] + [_slab(_dot(fp, closed, a, 10), 80, 110, "red", "cylinder") for a in (0.25, 0.75)]
         + [_slab(_dot(fp, closed, 0.5, 12), 80, 90, "orange", "cylinder")])
    fp = _fp(A, longs[1], 280, 60, 50, 45)                              # rolling ladder, kept off the niche face
    _look(D, "Ladder", _dot(_strip(fp, OPP[longs[1]], 2), longs[1], 0.5, 8), 115, 125,
          "A number stencilled on the ladder rail, so it goes back to the right row.", mat="white",
          dress=[_slab(_strip(fp, TURN[longs[1]], 5), 0, 220, "metal"), _slab(_strip(fp, OPP[TURN[longs[1]]], 5), 0, 220, "metal")]
          + [_slab(fp, z, z + 3, "metal") for z in (40, 80, 120, 160, 200)])
    _one(D, "Bench", _fp(A, closed, 30, 150, 40, 5), 0, 45, "wood")
    _one(D, "MopPail", _fp(A, closed, -30, 35, 35, 5), 0, 35, "yellow", "cylinder")
    _one(D, "Bin", _fp(A, closed, -90, 40, 40, 5), 0, 70, "metal", "cylinder")
    open_end = OPP[closed]
    for i, t in enumerate(range(200, int(_len(A, longs[0])) - 100, 450)):
        x, y = _c(_fp(A, longs[0], t, 0, 0, 120))
        _tube(D, x, y, A.h - 6, _axis(longs[0]), k=4500, i=3.0, r=600, flicker=(i == 2))
    x, y = _c(_fp(A, open_end, None, 0, 0, 30))
    D.motion("Chime", "sway", (x, y, A.h - 40), size=(10, 10, 40), mat="metal", rate=12)
    _birds(D, [_c(_fp(A, open_end, _len(A, open_end) * f, 0, 0, 150)) for f in (0.3, 0.7)], size=(12, 6, 8))
    _walk(D, _band(A, longs[0], 110, 0.3, 0.5), body="quinn", speed=40, pause=14)
    _walk(D, _band(A, longs[1], 120, 0.8, 0.2), body="manny", speed=50, pause=6)
    return _done(D)


def dress_phone_stall(ch, area, seed=0, **opts):
    """A11 phone-repair unit in an electronics mall: L of glass counters 1.2 x 0.5 x 0.9 at the front, repair
    bench with a magnifier lamp and parts drawers, shelves to the ceiling at the back, a bead curtain to the
    back room (hung in a doorway in the back wall if there is one), promo flags, cool downlights."""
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
        _put(D, "Shelves", _shelf(D, _fp(A, back, t, 120, 40), back, A.h - 10, 6, "white", D.rng.choice(("paper", "blue", "dark"))))
    for k in range(6):                                                  # bead curtain strands
        x, y = _c(_fp(A, back, a + 8 + k * (b - a - 16) / 5, 0, 0, 2))
        D.motion("Beads", "sway", (x, y, 108), size=(6, 2, 190) if back in "NS" else (2, 6, 190), mat="red" if k % 2 else "fabric", rate=7, phase=k * 0.7)
    _one(D, "LightBox", _fp(A, left, _far(entry, 50), 200, 12), A.h - 80, A.h - 30, "ledblue")
    _one(D, "CCTV", _fp(A, right, _far(entry, 5), 18, 18), A.h - 18, A.h - 4, "dark", "cylinder")
    for k in range(3):
        x, y = _c(_fp(A, entry, _len(A, entry) * (0.2 + 0.3 * k), 0, 0, 40))
        D.motion("Flag", "sway", (x, y, A.h - 50), size=(40, 2, 60) if entry in "NS" else (2, 40, 60), mat="red", rate=5, phase=k)
    for f in (0.25, 0.5, 0.75):
        D.lamp("Downlight", (*_c(_fp(A, left, _len(A, left) * f, 0, 0, A.w / 2 if left in "WE" else A.d / 2)), A.h - 15), 6500, 7.0, 500)
    _walk(D, [_c(_fp(A, back, a - 80, 0, 0, 100)), _c(_fp(A, right, _near(entry, 240), 0, 0, 110))], body="manny", speed=60, pause=7)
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
    console = [_slab(fp, 0, 45, "wood"), _slab(_seg(_strip(fp, left, 6), left, 0.1, 0.9), 75, 155, "dark"),
               _slab(_strip(_seg(_strip(fp, left, 7), left, 0.12, 0.88), OPP[left], 1), 78, 152, "screen")]
    _look(D, "Badge", _dot(_strip(fp, OPP[left], 20), left, 0.8, 10), 45, 46, "A work badge on the console, lanyard coiled, photo face up.",
          mat="white", dress=console) or _put(D, "Console", console)
    x, y = _c(_fp(A, back, 50, 150, 160))                               # a four-seat dining set by the balcony glass
    _look(D, "Letters", _sq(x + 25, y, 24, 12), 75, 77, "Letters from the hospital on the table. None of them opened.",
          dress=_dining(x, y, back, 140, 80, 2))
    _look(D, "ShelterDoor", _fp(A, left, _near(entry, 5), 80, 10), 0, 200,
          "The shelter door is open a hand's width. Boxes inside, labels to the wall.", mat="metal")
    fp = _fp(A, back, 260, 50, 50)
    _look(D, "Plant", fp, 0, 45, "The plant by the glass has dropped most of its leaves onto the tile.", mat="brick", shape="cylinder",
          dress=[_slab(_inset(fp, 8), 45, 120, "green", "cylinder")])
    fp = _fp(A, right, _far(entry, 5), 280, 95)                         # L-shaped sofa, chaise at the near end
    chaise = _fp(A, right, _len(A, right) - 5 - 280 if entry in "SW" else 5, 95, 165)
    _put(D, "Sofa", _sofa(fp, right, "concrete") + [_slab(chaise, 0, 42, "concrete")])
    _one(D, "AirCon", _fp(A, back, -110, 100, 25), 230, 262, "white")
    fp = _fp(A, entry, -5, 140, 60)                                     # desk corner with a monitor
    x, y = _c(_fp(A, entry, -5, 140, 60, 70))
    _put(D, "Desk", [_slab(fp, 71, 75, "white"), _slab(_strip(fp, TURN[entry], 4), 0, 71, "metal"), _slab(_strip(fp, OPP[TURN[entry]], 4), 0, 71, "metal"),
                     _slab(_dot(_strip(fp, entry, 20), entry, 0.5, 18), 75, 85, "dark"),
                     _slab(_seg(_strip(_strip(fp, entry, 20), OPP[entry], 3), entry, 0.3, 0.7), 85, 120, "screen")]
         + _stool(x, y, r=26, h=48, mat="dark"))
    _one(D, "ShoeCabinet", _fp(A, entry, 30, 100, 35), 0, 100, "wood")
    fp = _fp(A, left, _near(entry, 88), 40, 40)
    if _put(D, "SideTable", [_slab(fp, 0, 55, "wood"), _slab(_dot(fp, left, 0.5, 10), 55, 72, "dark", "cylinder")]):
        name = D.lamp("Speaker", (*_c(fp), 75), 7000, 0.4, 80)
        D.motion("SpeakerPulse", "flicker", (*_c(fp), 73), light=name, rate=2)
    _put(D, "VacuumDock", [_slab(_fp(A, back, 210, 30, 12), 0, 10, "white"), _slab(_fp(A, back, 208, 34, 34, 14), 0, 9, "dark", "cylinder")])
    _one(D, "Cat", _fp(A, back, 330, 45, 25, 20), 0, 18, "fabric", "cylinder")
    _put(D, "Bookshelf", _shelf(D, _fp(A, left, _far(entry, 5), 120, 35), left, 80, 2, "wood"))
    x, y = _c(_fp(A, right, _near(entry, 115), 40, 40))
    if _put(D, "FloorLamp", _pole(x, y, 150, (40, 40, 30, "lamp"), r=4) + [_slab(_sq(x, y, 30, 30), 0, 3, "dark", "cylinder")]):
        D.lamp("FloorLampLight", (x, y, 160), 2700, 2.0, 350)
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
