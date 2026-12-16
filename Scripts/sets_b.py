"""Set dressers for work and care places: Part B of design/art/location-references.md ([B1]..[B10] = its sections).

dress_<kind>(ch, area, seed=0, **opts) dresses one room or ground of a Chapter to the reference's real proportions:
furniture and fittings in a band along the walls (the middle and every doorway stay clear), 2-4 things to look at,
and signs of life. SIZES gives the reference footprint (w, d, h cm) of each kind, for chapter authors and the check.

Pieces are built in wall-local cm (u along the wall, v out into the room, z up) and placed whole by _put: one
keep_clear test on the piece's footprint, then every box named through the Dresser. Dresser.prop alone cannot
stack parts (a table top over its leg overlaps in plan, which keep_clear refuses), hence _put.
"""
import random

from sets_common import (Dresser, keep_clear, facing, FAB_IV, FAB_WHEELCHAIR, FAB_BENCH, FAB_BED, FAB_CHAIR, FAB_LOCKER,
                         FAB_MUG)
from sets_a import MODELS

# kind: (w, d, h) cm. (est.) where the reference only estimates or gives no figure.
SIZES = {
    "ambulance": (359, 208, 198),        # Type C box body on a Sprinter, inside [B1]
    "crew_room": (550, 400, 270),        # (est.)
    "ae_corridor": (1200, 540, 300),     # 2.4 m bed corridor + 3 m deep trolley cubicles of 7.5 m2 [B2]
    "resus_bay": (500, 500, 300),        # 25 m2, 3.0 m ceiling [B2]
    "clinic": (400, 400, 270),           # 16 m2 consult room; 25 m2 or more is dressed as the waiting hall [B3]
    "care_lounge": (800, 600, 280),      # (est.)
    "care_room": (700, 600, 270),        # four-bed room, 1 m between beds (est.) [B4]
    "front_counter": (2000, 1500, 300),  # hall 15 x 20 m, 3.0 m (est.) [B5]
    "office_floor": (1500, 1000, 280),   # 2.8 m floor to ceiling [B6]; plan (est.)
    "pantry": (450, 350, 270),           # 3.5 x 4.5 m (est.) [B7]
    "key_room": (400, 500, 280),         # (est.)
    "lab": (1200, 800, 320),             # 3.0-3.5 m ceiling (est.) [B8]
    "warehouse": (1800, 1200, 500),      # (est.)
    "meeting": (600, 450, 280),          # 4.5 x 6 m, 2.8 m (est.) [B9]
    "mediation": (400, 400, 270),        # (est.)
    "farewell": (500, 400, 270),         # sitting room 4 x 5 m (est.) [B10]
}
WALL = 1.0  # walls stand outside the room line; keep 1 cm off them


# ---------------- placing ----------------
def B(w, d, h, mat, u=0.0, v=0.0, z=0.0, shape="box"):
    """One box of a piece in wall-local cm: u along the wall, v out from it, z up."""
    return (u, v, z, u + w, v + d, z + h, mat, shape)


def L(w, d, h, u=0.0, v=0.0, z=0.0):
    """A look's box with nothing of its own to show: the model under it is the thing looked at."""
    return B(w, d, h, "paper", u, v, z, "")


def _face(shape, side):
    """A piece's shape with "@wall[turn]" made the yaw that backs it onto wall `side`."""
    path, wall, turn = shape.rpartition("@wall")
    return facing(path, side, float(turn or 0)) if wall else shape


def _len(A, side):
    return A.w if side in "NS" else A.d


def _xy(A, side, u, v):
    return {"S": (A.x0 + u, A.y0 + v), "N": (A.x0 + u, A.y1 - v),
            "W": (A.x0 + v, A.y0 + u), "E": (A.x1 - v, A.y0 + u)}[side]


def _world(A, side, u, b):
    (ax, ay), (bx, by) = _xy(A, side, u + b[0], WALL + b[1]), _xy(A, side, u + b[3], WALL + b[4])
    return (min(ax, bx), min(ay, by), b[2]), (max(ax, bx), max(ay, by), b[5])


def _walls(A):
    """The four sides: those with no doorway first, then the longest first."""
    return sorted("SNWE", key=lambda s: (any(o["side"] == s for o in A.openings), -_len(A, s)))


def _put(D, side, u, base, piece, look=None, margin=60.0):
    """Place a piece (and its optional look = (line, box)) at u along a wall if its whole footprint is clear."""
    boxes = [_world(D.area, side, u, b) for b in piece + ([look[1]] if look else [])]
    lo = (min(l[0] for l, h in boxes), min(l[1] for l, h in boxes), min(l[2] for l, h in boxes))   # a wall-hung piece may go over furniture
    hi = (max(h[0] for l, h in boxes), max(h[1] for l, h in boxes), max(h[2] for l, h in boxes))
    if not keep_clear(D.ch, D.area, lo, hi, margin):
        return False
    for (l, h), b in zip(boxes, piece):
        D.ch.prop(D._name(base), l, h, b[6], _face(b[7], side))
    if look:
        (l, h), b = boxes[-1], look[1]
        D.ch.examine(D._name(base + "Look"), ((l[0] + h[0]) / 2, (l[1] + h[1]) / 2, l[2]), look[0],
                     size=(h[0] - l[0], h[1] - l[1], h[2] - l[2]), mat=b[6], shape=_face(b[7], side))
    return True


def _row(D, side, items, start=0.0, gap=0.0, margin=60.0, step=15.0):
    """Items (base, piece[, look]) along one wall in order, each slid along until it fits. Returns each u or None."""
    u, end, out = start, _len(D.area, side) - WALL, []
    for base, piece, *look in items:
        look, u0 = (look[0] if look else None), u
        w = max(b[3] for b in piece + ([look[1]] if look else []))
        while u + w <= end and not _put(D, side, u, base, piece, look, margin):
            u += step
        if u + w > end:
            D.skipped += 1
            u = u0
            out.append(None)
        else:
            out.append(u)
            u += w + gap
    return out


def _at(D, base, x, y, piece, look=None):
    """A free-standing piece with its local origin at world (x, y), built along +x and +y."""
    dv = y - D.area.y0 - WALL
    sh = lambda b: (b[0], b[1] + dv, b[2], b[3], b[4] + dv, b[5], b[6], b[7])
    ok = _put(D, "S", x - D.area.x0, base, [sh(b) for b in piece], look and (look[0], sh(look[1])))
    D.skipped += not ok
    return ok


def _beside_door(D, base, piece, look=None):
    """A small wall plaque just beside a doorway (a card reader, a booking panel); flat, so no margin beyond the story's own."""
    w = max(b[3] for b in piece + ([look[1]] if look else []))
    for o in D.area.openings:
        off = D.area.x0 if o["side"] in "NS" else D.area.y0
        for u in (o["b"] - off + 25, o["a"] - off - 25 - w):
            if _put(D, o["side"], u, base, piece, look, margin=0.0):
                return True
    D.skipped += 1
    return False


def _walk(D, side, u0, u1, v, body="quinn", speed=80.0, pause=4.0):
    """Someone pacing along a wall v cm out, on the longest stretch of u0..u1 (sampled every ~20 cm) that is clear
    of props, the story and doorways; skipped if that stretch is under 1.5 m."""
    A = D.area
    n = max(10, int(abs(u1 - u0) / 20))
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    best, run = (0, -1), None
    for i, u in enumerate(us):
        x, y = _xy(A, side, u, v)
        if keep_clear(D.ch, A, (x - 25, y - 25, 0), (x + 25, y + 25, 180), 0.0):
            run = i if run is None else run
            best = (run, i) if i - run > best[1] - best[0] else best
        else:
            run = None
    if best[1] < 0 or abs(us[best[1]] - us[best[0]]) < 150:
        D.skipped += 1
        return None
    return D.walker("Walker", [_xy(A, side, us[best[0]], v), _xy(A, side, us[best[1]], v)], body=body, speed=speed, pause=pause)


def _curtain(D, side, u0, v0, u1, v1, rate=3.0):
    """A hospital curtain on a straight track (hem 35 cm up [B2], 2 m drop) from wall-local (u0, v0) to (u1, v1)."""
    A = D.area
    (ax, ay), (bx, by) = _xy(A, side, u0, WALL + v0), _xy(A, side, u1, WALL + v1)
    if not keep_clear(D.ch, A, (min(ax, bx) - 2, min(ay, by) - 2, 0), (max(ax, bx) + 2, max(ay, by) + 2, 235), 0.0):
        D.skipped += 1
        return None
    return D.motion("Curtain", "sway", ((ax + bx) / 2, (ay + by) / 2, 135), yaw=0 if abs(bx - ax) >= abs(by - ay) else 90,
                    size=(max(abs(bx - ax), abs(by - ay)), 2, 200), mat="fabric", rate=rate, phase=D.rng.random())


def _tube(D, x, y, kelvin=4000, intensity=5.0, radius=600, flicker=False):
    """A ceiling light; flicker=True makes it a tired tube."""
    lamp = D.lamp("Light", (x, y, D.area.h - 10), kelvin, intensity, radius)
    if flicker:
        D.motion("Tired", "flicker", (x, y, D.area.h - 5), light=lamp, rate=25)
    return lamp


def _glow(D, x, y, z, kelvin=7500, intensity=2.0, radius=300, rate=40):
    """A screen's flickering light (a TV, a monitor, a status LED)."""
    lamp = D.lamp("Glow", (x, y, z), kelvin, intensity, radius)
    D.motion("Screen", "flicker", (x, y, z + 5), light=lamp, rate=rate, sound="")  # a screen is silent


def _start(ch, area, kind, seed):
    D = Dresser(ch, area, kind, seed)
    D.p0, D.t0 = len(ch.props), len(ch.things)
    return D


def _done(D, **kw):
    return {"props": len(D.ch.props) - D.p0, "examines": len(D.ch.things) - D.t0, "skipped": D.skipped, **kw}


# ---------------- pieces (wall-local, back against the wall at v = 0) ----------------
# Each is a modelled piece (tools/blender/*.py -> /Game/Custom/Models/lsw_<kind>, or a Fab / Poly Haven one from
# sets_a.MODELS) stretched into the footprint and height of the box assembly it replaced, its back to the wall.
_CM = "/Game/Custom/Models"
_FRONT_YAW = {"N": 0, "W": 90, "S": 180, "E": 270}


def M(kind, w, d, h, u=0.0, v=0.0, z=0.0, tint="", turn=0, **slots):
    """One modelled piece: lsw_<kind>, a sets_a.MODELS kind or a mesh path, stretched into the wall-local box with its
    front to the room (turn=180: to the wall); tint recolours every slot, slots (Top="wood") the ones named."""
    if kind in MODELS:
        path, _, front = MODELS[kind]
        turn -= _FRONT_YAW[front]
    else:
        path = kind if kind.startswith("/") else f"{_CM}/lsw_{kind}/"
    marks = tint or ",".join(f"{k}={m}" for k, m in slots.items())
    return B(w, d, h, tint or next(iter(slots.values()), "metal"), u, v, z,
             f"{path}!" + (f"#{marks}" if marks else "") + f"@wall{turn % 360 or ''}")


def _tile(kind, w, d, h, unit, u=0.0, v=0.0, z=0.0, **slots):
    """A run w long of `kind` pieces about `unit` wide each, side by side."""
    n = max(1, round(w / unit))
    return [M(kind, w / n, d, h, u + w * i / n, v, z, **slots) for i in range(n)]


def _cab(w, d, h, mat="laminate", drawer=False, top=None, u=0.0, v=0.0):
    """Cupboards against the wall: wardrobes when tall, else sideboards (drawer=True: a drawer chest), 90 cm each."""
    if h >= 150:
        return _tile("wardrobe", w, d, h, 120, u, v, Body=mat)
    return _tile("cabinet_drawers" if drawer else "cabinet", w, d, h, 90, u, v, Body=mat, Top=top or mat)


def _counter(w, d=60, h=90, body="laminate", top="worktop", sink=None):
    """Kitchen base units under their worktops, 60 or 90 cm each; sink: u of the sink, whose unit gets bowl and tap."""
    n = max(1, round(w / 90))
    k = None if sink is None else min(n - 1, int(sink * n / w))
    p = [M("sink_unit" if i == k else "base_unit2" if w / n >= 75 else "base_unit", w / n, d, h, w * i / n, Body=body, Top=top)
         for i in range(n)]
    return p + ([M("tap", 6, 22, 32, w * (k + 0.5) / n - 3, 0, h)] if k is not None else [])


def _wall_cab(w, d=35, z0=150, h=70, mat="cabinet"):
    """Wall cabinets d deep from z0, 60 or 90 cm each."""
    return _tile("wall_unit2" if w >= 75 else "wall_unit", w, d, h, 90, 0, 0, z0, Body=mat)


def _table(w, d, h=74, top="wood", round=False, u=0.0, v=0.0):
    """A table: round on a pedestal, else a square top on steel legs."""
    return [M("round_table" if round else "table_metal", w, d, h, u, v, Top=top)]


def _stool(u=0.0, v=0.0, h=45, r=36):
    return [M("wheel_stool", r, r, h, u, v, Vinyl="dark")]


def _chair(u=0.0, v=0.0, w=46, h=45, mat="fabric", flip=False):
    """A padded chair, its back on the wall side (the sitter faces the room) unless flip."""
    return [M("chair_padded", w, w * 1.25, h + 50, u, v, turn=180 if flip else 0)]


def _monitor(u, v, z, w=50):
    """A flat monitor on its stand on a desk at z, its foot at (u, v)."""
    return [M("monitor", w, 22, w * 0.84, u, v, z, Screen="screen")]


def _beam(n=3, mat="teal"):
    """Beam seating, 3 seats 177 x 60.5 x 84.5 cm, seats 44 cm high at 60.5 cm centres [B3]."""
    return [M("beam_seats", 177 if n == 3 else 60.5 * n - 4.5, 61, 85, Seat=mat)]


def _sofa(w=200, d=85, mat="fabric", pillow="orange"):
    """A sofa (an armchair under 120 cm), back to the wall, 82 high, throw pillows on a long one."""
    kind = "armchair" if w < 120 else "sofa_modern" if w >= 170 else "sofa"
    return [M(kind, w, d, 82)] + ([M("pillows", 70, 40, 18, w * 0.25 - 35, 15, 40, tint=pillow)] if pillow and w >= 170 else [])


def _shelf(w, d, h, n=3, mat="metal", goods="cardboard", rng=None):
    """Longspan shelving bays 180 wide, cartons on the lower decks."""
    return _tile("longspan", w, d, h, 180, Frame=mat, Carton=goods)


def _reception(w, v, h=105):
    """A standing service counter w long, its staff side v cm off the wall, 70 deep, an acrylic shield on top."""
    return _tile("reception", w, 72, h + 30, 180, 0, v, Band="teal")


def _rack(k=1):
    """k 42U racks side by side, 60 x 107 x 199 cm each [B6]."""
    return [M("server_rack", 60, 107, 199, 60 * i) for i in range(k)]


def _tv(w=110, h=65):
    """A low cabinet with a set-top box, the screen wall-hung above it (the dresser adds its glow)."""
    return _cab(w + 40, 45, 50, "wood") + [M("info_screen", w, 5, h, 20, 0, 95, Screen="screen"), M("settop", 24, 18, 5, 12, 8, 50)]


def _plant(u=0.0):
    return [M("plant_tall", 60, 60, 125, u)]


# ---------------- dressers ----------------
def dress_ambulance(ch, area, seed=0, margin=10.0, stretcher=True, **opts):
    """SCDF ambulance patient compartment [B1]: stretcher centre-left, bench and oxygen right, attendant seat at the head.
    margin is tighter than elsewhere: the body is barely 2 m wide."""
    D = _start(ch, area, "ambulance", seed)
    A = D.area
    left, right = ("S", "N") if A.w >= A.d else ("W", "E")
    head = sorted([s for s in "SNWE" if s not in (left, right)], key=lambda s: any(o["side"] == s for o in A.openings))[0]
    if _row(D, left, [("Cabinets", [M("med_lockers", 206, 30, 62, z=122), M("drawer_bank", 60, 30, 80)],
                       ("Drug-dose card taped to the drawers, its corners worn soft.", B(15, 1, 21, "paper", 20, 30, 45)))], margin=margin)[0] is None:
        _row(D, left, [("Lockers", [M("med_lockers", 100, 30, 62, z=122)])] * 2, margin=margin)   # the story fills the floor: overhead lockers
    if stretcher:  # power stretcher 2.06 x 0.58 m [B1]; the story's patient usually takes its place
        _row(D, left, [("Stretcher", [M("stretcher", 206, 62, 90, 0, 50)])], margin=margin)
    if _row(D, right, [
            ("Oxygen", [M("oxygen", 40, 20, 100)], ("Oxygen gauge. The needle sits at the half mark.", L(8, 4, 8, 6, 17, 92))),
            ("Bench", [M("squad_bench", 150, 45, 85), M("med_lockers", 150, 35, 60, 0, 0, 125)],
             ("Glove box on its bracket, the lid torn open along one side.", M("tissues", 25, 12, 13, 60, 36, 105, tint="white")))],
            margin=margin)[1] is None:
        _row(D, right, [("Lockers", [M("med_lockers", 100, 35, 60, 0, 0, 125)])] * 3, margin=margin)
    _row(D, head, [("Seat", _chair() + [M("defib", 40, 25, 35, 50, 0, 110)])], margin=margin)  # LIFEPAK 15 [B1]
    cx, cy = A.centre()
    for f in (0.3, 0.7):  # cool-white LED, 300 lx on the patient [B1]
        D.lamp("Light", ((A.x0 + A.w * f, cy) if A.w >= A.d else (cx, A.y0 + A.d * f)) + (A.h - 5,), 6000, 4.0, 300)
    for i in range(2):  # loose straps
        D.motion("Strap", "sway", _xy(A, right, 60 + 90 * i, 20) + (A.h - 35,), size=(4, 1, 35), mat="dark", rate=8, phase=i * 0.4)
    return _done(D)


def dress_crew_room(ch, area, seed=0, **opts):
    """Ambulance station crew room [B1]: sofa and TV, roster board, kettle counter, radios charging, lockers, boots."""
    D = _start(ch, area, "crew_room", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Sofa", _sofa(200, 85)),
                   ("Board", [M("whiteboard", 120, 7, 93, 0, 0, 97)],
                    ("Shift roster. Names crossed out, the same names written in below.", B(30, 1, 20, "paper", 80, 2, 140)))])
    _row(D, w[1], [("Counter", _counter(180) + [M("microwave", 50, 40, 30, 110, 5, 90), B(9, 9, 10, "white", 56, 24, 90, FAB_MUG)],
                    ("Kettle. A ring of limescale where the water usually stops.", M("old_kettle", 22, 18, 22, 27, 20, 90))),
                   ("Lockers", [M("lockers", 120, 50, 180)])])
    tv = _row(D, w[2], [("TV", _tv()),
                        ("Radios", _cab(70, 30, 90) + [M("radio_charger", 60, 16, 25, 5, 5, 90)],
                         ("A radio left out of its charger, still switched on.", M("radio", 6, 18, 4, 48, 10, 90))),
                        ("Table", _chair(0, 15) + _table(120, 75, 74, "laminate", u=56))])
    if tv[0] is not None:
        _glow(D, *_xy(A, w[2], tv[0] + 75, 10), 125)
    _row(D, w[3], [("Boots", [M("boots", 30, 32, 16, 0, 5), M("boots", 30, 32, 16, 40, 5)])])
    cx, cy = A.centre()
    D.motion("Fan", "fan", (cx, cy, A.h - 35))
    _tube(D, *_xy(A, w[0], _len(A, w[0]) / 2, 120), 4000, 4.0, 500, flicker=True)
    _walk(D, w[0], _len(A, w[0]) * 0.2, _len(A, w[0]) * 0.8, 150, "manny", 110, 6)
    return _done(D)


def dress_ae_corridor(ch, area, seed=0, bay=250.0, **opts):
    """A&E corridor with curtained trolley bays [B2]: bays on the back wall, crash rail and seats on the other."""
    D = _start(ch, area, "ae_corridor", seed)
    A = D.area
    back = _walls(A)[0]
    front, L = {"S": "N", "N": "S", "W": "E", "E": "W"}[back], _len(A, back)
    n = int(L // bay)
    for i in range(n):  # trolley 2.06 x 0.58 m [B1], head to a bed-head panel; sharps bin in the first bay
        look = ("Sharps bin, filled almost to the line.", M("sharps_bin", 20, 15, 25, 70, 0, 110)) if i == 0 else None
        D.skipped += not _put(D, back, i * bay + (bay - 58) / 2, "Trolley",
                              [M("stretcher", 62, 206, 90, -2, 16, turn=90), M("bed_pendant", 120, 15, 40, -31, 0, 120),
                               B(42, 42, 200, "metal", 70, 40, 0, FAB_IV + "@wall")], look)
    for i in range(1, n):
        _curtain(D, back, i * bay, 10, i * bay, 290)
    _row(D, front, [("Seats", _beam(3), ("A queue ticket left on a seat, folded once.", B(6, 9, 0.5, "paper", 85, 25, 44))),
                    ("Wheelchair", [B(66, 98, 90, "metal", 0, 10, 0, FAB_WHEELCHAIR + "@wall")]),
                    ("Rail", [M("handrail", 200, 8, 10, 0, 0, 85)], ("Gel dispenser. Two presses for half a palm.", M("hand_rub", 10, 12, 30, 94, 0, 115))),
                    ("Board", [], ("Whiteboard of bays and initials. One row wiped with a thumb.", M("whiteboard", 150, 7, 85, 0, 0, 95))),
                    ("Rail", [M("handrail", 200, 8, 10, 0, 0, 85)]), ("Rail", [M("handrail", 200, 8, 10, 0, 0, 85)])], start=60)
    for f in (0.25, 0.5, 0.75):  # corridor night level is low [B2]
        _tube(D, *_xy(A, front, L * f, 120), 4000, 3.0, 500, flicker=f == 0.75)
    _walk(D, front, L * 0.15, L * 0.85, 140, "manny", 130, 2)       # a porter with an empty trolley
    _walk(D, back, L * 0.05, L * 0.4, 250, "quinn", 110, 5)         # a nurse along the bay fronts
    return _done(D)


def dress_resus_bay(ch, area, seed=0, **opts):
    """Resuscitation bay [B2]: services panel and monitor on the head wall, carts and supplies round the sides."""
    D = _start(ch, area, "resus_bay", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Pendant", [M("bed_pendant", 200, 25, 50, 0, 0, 120), M("monitor", 40, 22, 34, 150, 25, 160, Screen="screen")])],
         start=_len(A, w[0]) / 2 - 100)
    _row(D, w[1], [("Crash", [M("crash_cart", 60, 45, 95), M("defib", 42, 25, 32, 9, 10, 95)],
                    ("Crash cart. The seal tag on its drawers already snapped.", B(4, 1, 6, "yellow", 28, 45, 70))),
                   ("Supplies", [M("supply_cabinet", 120, 40, 200)]),
                   ("Drip", [M("iv_pole", 55, 55, 200)])])
    _row(D, w[2], [("Sink", _counter(100, 60, 90, "laminate", "worktop", sink=50),
                    ("Gel dispenser, nearly empty. It coughs.", M("hand_rub", 10, 12, 30, 85, 0, 115))),
                   ("Ventilator", [M("ventilator", 50, 50, 130)]),
                   ("Sharps", [], ("Sharps bin, three-quarters full.", M("sharps_bin", 30, 15, 40, 0, 0, 110)))])
    cx, cy = A.centre()
    D.lamp("Exam", (cx, cy, A.h - 10), 4500, 12.0, 450)  # examination 1000 lx [B2]
    _walk(D, w[1], _len(A, w[1]) * 0.2, _len(A, w[1]) * 0.7, 140, "quinn", 125, 2)
    _walk(D, w[2], _len(A, w[2]) * 0.3, _len(A, w[2]) * 0.8, 140, "manny", 115, 3)
    return _done(D)


def dress_clinic(ch, area, seed=0, part=None, **opts):
    """Outpatient clinic [B3]. part="consult" (default under 25 m2): desk, couch, sink, curtain; else the waiting hall."""
    D = _start(ch, area, "clinic", seed)
    A = D.area
    w = _walls(A)
    if (part or ("consult" if A.w * A.d < 250000 else "waiting")) == "consult":
        _row(D, w[0], [("Desk", [M("desk", 140, 70, 74, Top="laminate", Body="laminate")] + _monitor(45, 4, 74)
                        + [M("keyboard", 44, 16, 3, 48, 30, 74), B(21, 28, 3, "paper", 110, 25, 74)],
                        ("A box of tissues on the desk, one pulled halfway out.", M("tissues", 24, 12, 9, 10, 45, 74))),
                       ("Chairs", _chair() + _chair(56))])
        couch = _row(D, w[1], [("Couch", [M("couch", 190, 65, 70)]),
                               ("IV", [B(42, 42, 200, "metal", 0, 20, 0, FAB_IV + "@wall")]),
                               ("Sink", _counter(60, 50, 90, sink=30))])
        if couch[0] is not None:
            _curtain(D, w[1], couch[0], 110, couch[0] + 190, 110)
        _row(D, w[2], [("BP", [], ("Blood-pressure machine, its print-out still curled.", M("bp_monitor", 45, 45, 135))),
                       ("Bin", [M("pedal_bin", 30, 30, 45)]), ("Cabinet", _cab(80, 40, 180))])
        D.lamp("Exam", A.centre() + (A.h - 10,), 4000, 10.0, 400)  # exam area 1000 lx [B3]
        return _done(D, part="consult")
    _row(D, w[0], [("Reception", _chair(97, 10, 45) + _reception(240, 100)),
                   ("Screen", [], ("Queue screen. The numbers are not called in order.", M("info_screen", 130, 8, 75, 0, 0, 175, Screen="screen")))])
    _row(D, w[1], [("Seats", [B(177, 60, 90, "metal", 0, 0, 0, FAB_BENCH + "@wall")]), ("Seats", _beam(3)),
                   ("Pamphlets", [M("pamphlet_rack", 60, 30, 150)], ("Pamphlet rack. Falls, diabetes, a kidney drawn smiling.", L(56, 4, 30, 2, 26, 100)))])
    _row(D, w[2], [("Seats", _beam(3)), ("Wheelchair", [B(66, 98, 90, "metal", 0, 10, 0, FAB_WHEELCHAIR + "@wall")]),
                   ("BP", [M("bp_kiosk", 60, 70, 110)] + _stool(74.5, 24.5, 45, 36),
                    ("Blood-pressure kiosk, a print-out still curled in the slot.", L(30, 20, 15, 15, 50, 95))),
                   ("Water", [M("water_dispenser", 32, 36, 140)])])
    for s in w[:2]:  # waiting area 200 lx [B3]
        D.lamp("Light", _xy(A, s, _len(A, s) / 2, 200) + (A.h - 10,), 4500, 5.0, 700)
    _walk(D, w[1], _len(A, w[1]) * 0.1, _len(A, w[1]) * 0.6, 120, "quinn", 95, 6)   # an old patient with her folder
    _walk(D, w[2], _len(A, w[2]) * 0.3, _len(A, w[2]) * 0.8, 130, "manny", 110, 4)   # a helper with an umbrella
    return _done(D, part="waiting")


def dress_care_lounge(ch, area, seed=0, **opts):
    """Nursing-home lounge [B4]: the upright piano, visiting sofas, wall TV, geriatric chairs, tea trolley, handrails."""
    D = _start(ch, area, "care_lounge", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Piano", [M("piano_up", 153, 61, 121), M("padded_bench", 76, 36, 48, 38.5, 80)],  # 1.21 x 1.53 x 0.61 m [B4], and its bench
                    ("Piano. One key stays down after you lift your finger.", L(2, 14, 1, 70, 44, 76))),
                   ("Sofa", _sofa(200, 85)),
                   ("Photos", [], ("Birthday photo board. Paper hats on everyone, the nurse too.", M("noticeboard", 100, 3, 70, 0, 0, 100)))])
    geri = [B(70, 90, 100, "teal", 0, 0, 0, FAB_CHAIR + "@wall")]   # the kit's padded visitor chair, about life size
    tv = _row(D, w[1], [("TV", _tv()), ("Recliner", geri, ("A lap blanket, hand-knitted, folded over the arm.", M("blanket_folded", 12, 40, 8, 3, 28, 60, turn=90))),
                        ("Recliner", geri)])
    tvw = w[1]
    for alt in ((w[3], w[2], w[0]) if tv[0] is None else ()):   # the window has that wall: the TV hangs on another
        tvw, tv = alt, _row(D, alt, [("TV", _tv())])
        if tv[0] is not None:
            break
    if tv[0] is not None:
        _glow(D, *_xy(A, tvw, tv[0] + 75, 10), 125)
    _row(D, w[2], [("Logbook", [M("side_table", 60, 40, 75)], ("Visiting log. The same handwriting most Sundays.", M("condolence_book", 30, 22, 3, 15, 10, 75))),
                   ("Trolley", [M("trolley", 80, 45, 90)]),
                   ("Sofa", _sofa(160, 85))])
    _row(D, w[3], [("Rail", [M("handrail", 200, 8, 10, 0, 0, 85)]), ("Wheelchair", [B(66, 98, 90, "metal", 0, 12, 0, FAB_WHEELCHAIR + "@wall")]),
                   ("Rail", [M("handrail", 200, 8, 10, 0, 0, 85)])])  # 800-1000 mm [B4]
    for f in (1 / 3, 2 / 3):
        p = (A.x0 + A.w * f, A.centre()[1]) if A.w >= A.d else (A.centre()[0], A.y0 + A.d * f)
        D.motion("Fan", "fan", p + (A.h - 35,), phase=f)
        D.lamp("Light", p + (A.h - 10,), 3000, 5.0, 600)  # day lounge 200 lx, about 3000 K [B4]
    _walk(D, w[0], _len(A, w[0]) * 0.15, _len(A, w[0]) * 0.7, 160, "quinn", 100, 8)   # a volunteer
    _walk(D, w[2], _len(A, w[2]) * 0.2, _len(A, w[2]) * 0.8, 150, "manny", 110, 4)    # an aide with the tea
    return _done(D)


def dress_care_room(ch, area, seed=0, **opts):
    """Resident's room [B4]: care beds head to the wall with 1 m between, lockers, wardrobe, privacy curtain."""
    D = _start(ch, area, "care_room", seed)
    A = D.area
    w = _walls(A)
    bed = [B(99, 220, 80, "white", 0, 0, 0, FAB_BED + "@wall"), B(45, 45, 55, "laminate", 105, 0, 0, FAB_LOCKER + "@wall")]  # kit bed and locker
    us = _row(D, w[0], [("Bed", bed, ("Bed-end card. The name in marker, written large.", B(30, 1, 12, "white", 35, 220, 45))), ("Bed", bed)], start=30, gap=100)
    if None not in us:
        _curtain(D, w[0], (us[0] + 150 + us[1]) / 2, 10, (us[0] + 150 + us[1]) / 2, 230)
    _row(D, w[1], [("Bed", bed + [M("lime", 7, 7, 7, 118, 14, 55, tint="orange")],
                    ("Bedside locker. A comb, a mandarin, a hearing-aid case.", L(30, 20, 8, 112, 10, 55))), ("Bed", bed)],
         start=30, gap=100)
    _row(D, w[2], [("Wardrobe", _cab(80, 55, 190, "wood"), ("A family photo taped inside the wardrobe door.", B(15, 1, 20, "paper", 50, 60, 120))),
                   ("Commode", _chair(0, 0, 50, 45, "enamel")),
                   ("Rail", [M("handrail", 150, 8, 10, 0, 0, 85)])])
    D.lamp("Light", A.centre() + (A.h - 10,), 3000, 3.0, 500)  # corridors and rooms dim at night [B4]
    _walk(D, w[0], _len(A, w[0]) * 0.15, _len(A, w[0]) * 0.6, 258, "quinn", 100, 8)
    return _done(D)


def dress_front_counter(ch, area, seed=0, **opts):
    """Aegis service centre, "the Front" [B5]: kiosk at the door, numbered counters, beam seats, queue screens."""
    D = _start(ch, area, "front_counter", seed)
    A = D.area
    w = _walls(A)
    desk = _chair(67, 8, 45) + _reception(180, 110) + [M("info_screen", 40, 4, 25, 70, 110, 190, Screen="screen")]  # standing counter 1.05 m, acrylic shield, number screen [B5]
    us = _row(D, w[0], [("Counter", desk),
                        ("Counter", desk, ("A 'Counter closed' sign, the acrylic scratched from being moved.", M("card_standing", 30, 10, 20, 75, 140, 105))),
                        ("Counter", desk, ("Survey tablet on a stand. Four faces, from smiling to not.", M("monitor", 20, 12, 25, 140, 150, 105, Screen="screen")))], start=200)
    for u in [u for u in us if u is not None]:  # counter downlights, about 4000 K [B5]
        D.lamp("Downlight", _xy(A, w[0], u + 90, 140) + (A.h - 10,), 4000, 5.0, 400)
    _row(D, w[3], [("Kiosk", [], ("Ticket kiosk. The paper roll shows through a crack in the casing.", M("kiosk", 46, 36, 143, Screen="screen")))])
    _row(D, w[1], [("Seats", _beam(3), ("A dropped ticket. Someone has crossed out the estimate in pen.", B(6, 9, 0.5, "paper", 85, 25, 44))),
                   ("Screen", [M("info_screen", 200, 8, 115, 0, 0, 170, Screen="screen")]), ("Pillar", [M("plinth", 40, 40, 120)])], start=150)
    _row(D, w[2], [("Brand", [B(400, 10, 250, "laminate")]), ("Seats", _beam(3))], start=150)
    D.lamp("Light", A.centre() + (A.h - 10,), 4000, 6.0, 1200)  # waiting 200 lx [B5]
    _walk(D, w[0], _len(A, w[0]) * 0.15, _len(A, w[0]) * 0.6, 82, "quinn", 120, 5)     # staff swapping counters
    _walk(D, w[1], _len(A, w[1]) * 0.2, _len(A, w[1]) * 0.7, 150, "manny", 105, 6)     # a customer holding a box
    _walk(D, w[3], _len(A, w[3]) * 0.1, _len(A, w[3]) * 0.3, 200, "quinn", 105, 8)     # the greeter
    return _done(D)


def dress_office_floor(ch, area, seed=0, **opts):
    """Open-plan floor at night [B6]: review booths on the core wall (one still lit), desks, a cleaner, a guard."""
    D = _start(ch, area, "office_floor", seed)
    A = D.area
    w = _walls(A)
    booth = [M("booth", 180, 180, 165), M("keyboard", 44, 16, 3, 68, 32, 75)] + _monitor(37, 4, 75) + _monitor(93, 4, 75) \
        + _chair(65, 100, 50, 45, "fabric", flip=True)  # 1.8 m booths [B6]
    us = _row(D, w[0], [("Booth", booth, ("A sticky note on the monitor: a time, and a tick beside it.", B(8, 1, 8, "paper", 40, 16.5, 100))),
                        ("Booth", booth, ("A lanyard hung over the monitor, its card turned to the screen.", B(6, 2, 30, "blue", 120, 16.5, 86))),
                        ("Booth", booth)])
    if us[-1] is not None:  # one booth still occupied: its monitors' blue spill
        _glow(D, *_xy(A, w[0], us[-1] + 90, 60), 110, 7000, 1.5, 250, 10)
    desk = [M("desk_screen", 140, 74, 120, Top="laminate"), M("keyboard", 44, 16, 3, 46, 34, 75),
            B(21, 28, 3, "paper", 8, 25, 75)] + _monitor(42, 4, 75, 52)  # seated-privacy panel 1.07-1.37 m [B6]
    _row(D, w[1], [("Desk", desk, ("Kopi in a paper cup. Cold, with a skin on it.", M("paper_cup", 8, 8, 11, 110, 20, 75))), ("Desk", desk)])
    _row(D, w[2], [("Cart", [M("cleaning_cart", 90, 50, 100)])])  # cleaner's cart: bag, bucket, mop
    row, back = [], []   # benching in the middle (the floor's middle stood empty): a row of two desks, and its back-to-back twin
    for u in (0, 140):
        row += _chair(u + 47, 0) + [M("desk_screen", 140, 74, 120, u, 60, turn=180, Top="laminate"),
                                    M("monitor", 50, 22, 42, u + 45, 104, 75, turn=180, Screen="screen"), M("keyboard", 44, 16, 3, u + 48, 70, 75)]
        back += _chair(u + 47, 210, flip=True) + [M("desk_screen", 140, 74, 120, u, 134, Top="laminate"),
                                                  M("monitor", 50, 22, 42, u + 45, 138, 75, Screen="screen"), M("keyboard", 44, 16, 3, u + 48, 182, 75)]
    for piece in (row + back, row):          # pods first, then single rows where a pod won't go; a 90 cm aisle round each
        for y in range(int(A.y0) + 90, int(A.y1) - 90, 30):
            for x in range(int(A.x0) + 90, int(A.x1) - 370, 30):
                dv = y - A.y0 - WALL
                _put(D, "S", x - A.x0, "Pod", [(b[0], b[1] + dv, b[2], b[3], b[4] + dv, *b[5:]) for b in piece], margin=90.0)
    _row(D, w[3], [("Exit", [M("exit_sign", 36, 6, 15, 0, 0, 230)])])
    if opts.get("day"):  # office hours: every ceiling panel on, about 4 m apart
        nx, ny = max(1, round(A.w / 400)), max(1, round(A.d / 400))
        for i in range(nx):
            for j in range(ny):
                _tube(D, A.x0 + A.w * (i + 0.5) / nx, A.y0 + A.d * (j + 0.5) / ny, 4300, 4.0, 550)
    else:
        _tube(D, *_xy(A, w[1], _len(A, w[1]) * 0.3, 160), 4000, 4.0, 450)  # occupancy pools with dark between [B6]
        _tube(D, *_xy(A, w[0], _len(A, w[0]) * 0.75, 250), 4000, 3.0, 450, flicker=True)
    _walk(D, w[1], _len(A, w[1]) * 0.1, _len(A, w[1]) * 0.9, 150, "manny", 115, 3)   # the guard on rounds
    _walk(D, w[2], _len(A, w[2]) * 0.2, _len(A, w[2]) * 0.7, 140, "quinn", 95, 9)   # the cleaner
    return _done(D)


def dress_pantry(ch, area, seed=0, **opts):
    """Office pantry [B7]: 0.9 m counter with the sink mid-run, tall fridge, water dispenser, a round table."""
    D = _start(ch, area, "pantry", seed)
    A = D.area
    w = _walls(A)
    run = min(330.0, _len(A, w[0]) - 20)
    us = _row(D, w[0], [("Counter", _counter(run, 60, 90, "cabinet", "worktop", sink=run / 2) + _wall_cab(run) + [
        B(run, 1, 60, "glass", 0, 0, 90), M("microwave", 50, 40, 30, run - 70, 5, 90), M("coffee_machine", 30, 40, 40, 20, 5, 90),
        B(9, 9, 10, "white", 30.5, 46, 90, FAB_MUG), M("old_kettle", 22, 18, 22, run - 113, 25, 90)]
        + [B(9, 9, 10, "white", 60 + 14 * i, 25, 90, FAB_MUG) for i in range(3)],
        ("Mugs from old company events, the logo a little different on each.", L(40, 10, 10, 60, 25, 90)))])
    _row(D, w[1], [("Fridge", [M("fridge", 60, 70, 180)],
                    ("Fridge clean-out notice, dated Friday. Unlabelled food goes.", B(21, 1, 30, "paper", 20, 70, 120))),
                   ("Water", [M("water_dispenser", 32, 36, 140)])])
    _row(D, w[2], [("Table", _stool(0, 22) + _table(80, 80, 74, "white", True, 46) + _stool(136, 22),
                    ("A communal Milo tin. The scoop is buried somewhere inside.", M("biscuit_tin", 12, 12, 16, 80, 30, 74, Tin="green"))),
                   ("Bin", [M("pedal_bin", 35, 35, 60)])])
    if us[0] is not None:  # under-cabinet strip, about 3500 K [B7]
        D.lamp("Strip", _xy(A, w[0], us[0] + run / 2, 30) + (145,), 3500, 2.0, 250)
    _walk(D, w[0], 60, run, 110, "quinn", 105, 6)
    return _done(D)


def dress_key_room(ch, area, seed=0, **opts):
    """Server/key room [B6]: 42U rack rows, cooling unit, key cabinet, workbench, a card reader by the door."""
    D = _start(ch, area, "key_room", seed)
    A = D.area
    w = _walls(A)
    racks = _row(D, w[0], [("Racks", _rack(3))])
    _row(D, w[1], [("Racks", _rack(2)), ("Cooling", [M("crac", 80, 60, 190)])])
    _row(D, w[2], [("Keys", [], ("Key cabinet. One hook empty, its tag still hanging.", M("key_rack", 70, 6, 30, 0, 0, 110))),
                   ("Bench", [M("lab_bench", 120, 60, 72)],
                    ("A drawer key left in the lock, the fob still swinging.", M("keys", 6, 4, 2, 98, 60, 55, turn=90))),
                   ("Suppression", [M("suppression", 35, 35, 150)]), ("Sign", [B(40, 1, 30, "white", 0, 0, 150)])])
    _beside_door(D, "Reader", [], ("Card reader. The light is red.", M("card_reader", 5, 3, 14, 2, 0, 84)))  # 0.9 m [B6]
    if racks[0] is not None:
        _glow(D, *_xy(A, w[0], racks[0] + 50, 120), 120, 6500, 0.6, 200, 2)
    _tube(D, *A.centre(), 5000, 4.0, 500)
    return _done(D)


def dress_lab(ch, area, seed=0, **opts):
    """AI/robotics lab [B8]: standing benches with ESD mats, a rack wall, a fenced test area with two cradle docks."""
    D = _start(ch, area, "lab", seed)
    A = D.area
    w = _walls(A)
    bench = [M("esd_bench", 180, 76, 140)]  # 0.76 x 0.89 m [B8]
    _row(D, w[0], [("Bench", bench, ("Calibration sticker on the scope. The due date has passed.", L(40, 30, 20, 120, 10, 89.5))),
                   ("Bench", bench), ("Bench", bench)], margin=opts.get("margin", 60.0))
    _row(D, w[1], [("Racks", _rack(2))])
    dock = _row(D, w[2], [("Cradle", [M("mesh_fence", 5, 250, 120, turn=90), M("mesh_fence", 220, 5, 120, 0, 250), M("charge_dock", 114, 41, 40, 20, 5),
                                      M("charge_dock", 114, 41, 40, 150, 5)],  # dock 1.14 x 0.414 x 0.403 m [B8]
                           ("Scuff marks along the cradle's lip, all at one height.", B(114, 2, 5, "dark", 150, 46, 30)))])
    if dock[0] is not None:  # the charge LED blinking
        _glow(D, *_xy(A, w[2], dock[0] + 77, 55), 30, 6500, 0.4, 120, 1.5)
    for f in (0.3, 0.7):  # 500 lx at about 5000 K [B8]
        _tube(D, *_xy(A, w[0], _len(A, w[0]) * f, 250), 5000, 6.0, 700)
    _walk(D, w[0], _len(A, w[0]) * 0.1, _len(A, w[0]) * 0.6, 150, "quinn", 110, 6)
    return _done(D)


def dress_warehouse(ch, area, seed=0, **opts):
    """Basement returns/service level [B8]: dock door, longspan shelving, pallets, inspection table, parked forklift."""
    D = _start(ch, area, "warehouse", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Shelving", _shelf(180, 60, 200, 3, "orange", rng=D.rng)) for _ in range(2)])  # 2.0 x 1.8 x 0.6 m bays [B8]
    _row(D, w[1], [("Dock", [M("bollard", 15, 15, 100, 0, 20, Body="yellow"), M("roller_shutter", 300, 30, 300, 40),
                             M("bollard", 15, 15, 100, 365, 20, Body="yellow"), B(380, 10, 0.5, "yellow", 0, 150)]),
                   ("Forklift", [M("forklift", 100, 210, 220)],
                    ("A forklift parked, the key still in it.", L(4, 2, 8, 50, 100, 110)))])
    _row(D, w[2], [("Table", [M("table_metal", 180, 80, 90, Top="metal")],
                    ("Returns tag. Under 'reason', a sentence started and crossed out.", B(8, 12, 0.5, "paper", 100, 30, 90))),
                   ("Pallet", [M("pallet", 120, 100, 95)],  # 1.2 x 1.0 m (est.) [B8]
                    ("Barcode label half peeled, an older one showing underneath.", B(15, 1, 10, "white", 70, 95, 50)))])
    for f in (0.25, 0.5, 0.75):  # high-bays, about 200 lx [B8]
        _tube(D, *_xy(A, w[0], _len(A, w[0]) * f, A.d / 3 if w[0] in "NS" else A.w / 3), 4500, 6.0, 900, flicker=f == 0.75)
    _walk(D, w[2], _len(A, w[2]) * 0.05, _len(A, w[2]) * 0.4, 150, "quinn", 105, 8)   # a technician scanning returns
    return _done(D)


def dress_meeting(ch, area, seed=0, table=False, **opts):
    """Glass-box meeting room [B9]: 100-inch screen and credenza on the end wall, whiteboard, booking panel.
    table=True also sets the 10-seat table in the middle (skipped if the story has something there)."""
    D = _start(ch, area, "meeting", seed)
    A = D.area
    w = _walls(A)
    free = [s for s in w if not any(o["side"] == s for o in A.openings)] or w
    end = min(free, key=lambda s: _len(A, s))
    long_ = max(free, key=lambda s: _len(A, s))
    _row(D, end, [("Screen", [M("info_screen", 221, 6, 125, 0, 0, 95, Screen="screen")] + _cab(180, 45, 75, "wood", u=20),
                   ("A basket of HDMI dongles. None of them the right one.", M("basket", 25, 18, 8, 150, 15, 75)))])  # 2.5 m diagonal [B9]
    _row(D, long_, [("Whiteboard", [], ("Whiteboard. An old diagram, wiped, still there at an angle.", M("whiteboard", 180, 7, 104, 0, 0, 86))),
                    ("Chairs", _chair(0, 0, 50, 45, "dark") + _chair(60, 0, 50, 45, "dark")), ("Plant", _plant())])
    _beside_door(D, "Panel", [], ("Booking panel by the door. It says In use.", M("booking_panel", 20, 3, 14, 3, 0, 140)))
    if table:  # 10 seats: 2.4-3.0 x 1.07-1.22 m [B9]
        tw, td = (280, 115) if A.w >= A.d else (115, 280)
        cx, cy = A.centre()
        _at(D, "Table", cx - tw / 2, cy - td / 2, [M("table_metal", tw, td, 74, Top="wood")])
    for s in (end, long_):  # about 500 lx at 4000 K [B9]
        D.lamp("Light", _xy(A, s, _len(A, s) / 2, 150) + (A.h - 10,), 4000, 6.0, 500)
    return _done(D)


def dress_mediation(ch, area, seed=0, table=False, **opts):
    """Mediation room [B9]: soft armchairs, sideboard with tissues, water jug, plant, a warm dimmed floor lamp.
    table=True also sets the 1.5 m round table in the middle (skipped if the story has something there)."""
    D = _start(ch, area, "mediation", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Sideboard", _cab(140, 45, 80, "wood") + [M("frame_wide", 90, 3, 60, 25, 0, 130)],
                    ("A tissue box, the top one already pulled up.", M("tissues", 24, 12, 9, 20, 15, 80))),
                   ("Armchair", _sofa(75, 75))])
    lamp = _row(D, w[1], [("Lamp", [M("floor_lamp", 40, 40, 180)]),
                          ("Armchair", _sofa(75, 75)),
                          ("SideTable", [M("side_table", 45, 45, 55)], ("A water jug, sweating onto a folded napkin.", M("water_jug", 12, 12, 25, 16, 16, 55)))])
    _row(D, w[2], [("Plant", [], ("A plant someone waters. The soil is still dark.", M("plant_pot", 60, 60, 125)))])
    if lamp[0] is not None:  # warmer, about 3000 K, dimmed [B9]
        D.lamp("Lamp", _xy(A, w[1], lamp[0] + 20, 20) + (165,), 3000, 3.0, 400)
    if table:
        cx, cy = A.centre()
        _at(D, "Table", cx - 75, cy - 75, _table(150, 150, 74, "wood", True))
    D.lamp("Light", A.centre() + (A.h - 10,), 3000, 2.5, 500)
    return _done(D)


def dress_farewell(ch, area, seed=0, **opts):
    """Farewell suite sitting room [B10]: sofa bed, kitchenette, guestbook, flowers, nature art, a glass focal piece."""
    D = _start(ch, area, "farewell", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("SofaBed", _sofa(200, 90), ("A jacket folded over the armrest, something heavy in one pocket.", M("cardigan", 18, 40, 8, 0, 30, 62, Knit="dark"))),
                   ("SideTable", [M("side_table", 45, 45, 55), M("tissues", 24, 12, 9, 5, 5, 55), M("phone", 7, 15, 1, 32, 20, 55)])])  # a phone face down
    _row(D, w[1], [("Kitchenette", _counter(180, 60, 90, "wood", "laminate") + [
        M("old_kettle", 22, 18, 22, 17, 20, 90), M("microwave", 50, 40, 30, 110, 5, 90)],
        ("Half-drunk tea, the bag still in the cup.", M("mug", 12, 9, 10, 163, 25, 90))),
                   ("Guestbook", [], ("A guestbook open on a stand. The pen is a good one.", M("guestbook_stand", 40, 35, 105)))])
    _row(D, w[2], [("Console", [M("cn_console", 100, 40, 75), M("plant_small", 25, 25, 35, 37, 8, 75), M("frame_wide", 100, 3, 70, 0, 0, 120)]),  # flowers under a nature print [B10]
                   ("Plinth", [M("plinth", 40, 40, 100)], ("Glass artwork in the light. A leaf caught inside it.", B(30, 8, 45, "glass", 5, 16, 100))),
                   ("Armchair", _sofa(75, 75))])
    _row(D, w[3], [("Clock", [M("wall_clock", 30, 5, 30, 0, 0, 190)])])
    D.lamp("Light", A.centre() + (A.h - 10,), 2700, 3.0, 500)  # dimmable top light, about 2700 K [B10]
    D.lamp("Lamp", _xy(A, w[0], 230, 30) + (120,), 2700, 2.0, 300)
    _walk(D, w[2], _len(A, w[2]) * 0.1, _len(A, w[2]) * 0.9, 105, "quinn", 95, 10)   # family taking turns
    return _done(D)


DRESSERS = {
    "ambulance": dress_ambulance, "crew_room": dress_crew_room, "ae_corridor": dress_ae_corridor,
    "resus_bay": dress_resus_bay, "clinic": dress_clinic, "care_lounge": dress_care_lounge, "care_room": dress_care_room,
    "front_counter": dress_front_counter, "office_floor": dress_office_floor, "pantry": dress_pantry,
    "key_room": dress_key_room, "lab": dress_lab, "warehouse": dress_warehouse, "meeting": dress_meeting,
    "mediation": dress_mediation, "farewell": dress_farewell,
}
