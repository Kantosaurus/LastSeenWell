"""Set dressers for work and care places: Part B of design/art/location-references.md ([B1]..[B10] = its sections).

dress_<kind>(ch, area, seed=0, **opts) dresses one room or ground of a Chapter to the reference's real proportions:
furniture and fittings in a band along the walls (the middle and every doorway stay clear), 2-4 things to look at,
and signs of life. SIZES gives the reference footprint (w, d, h cm) of each kind, for chapter authors and the check.

Pieces are built in wall-local cm (u along the wall, v out into the room, z up) and placed whole by _put: one
keep_clear test on the piece's footprint, then every box named through the Dresser. Dresser.prop alone cannot
stack parts (a table top over its leg overlaps in plan, which keep_clear refuses), hence _put.
"""
from sets_common import Dresser, keep_clear, facing, FAB_IV, FAB_WHEELCHAIR, FAB_BENCH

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
    lo = (min(l[0] for l, h in boxes), min(l[1] for l, h in boxes), 0)
    hi = (max(h[0] for l, h in boxes), max(h[1] for l, h in boxes), max(h[2] for l, h in boxes))
    if not keep_clear(D.ch, D.area, lo, hi, margin):
        return False
    for (l, h), b in zip(boxes, piece):
        shape = facing(b[7][:-5], side) if b[7].endswith("@wall") else b[7]
        D.ch.prop(D._name(base), l, h, b[6], shape)
    if look:
        (l, h), b = boxes[-1], look[1]
        D.ch.examine(D._name(base + "Look"), ((l[0] + h[0]) / 2, (l[1] + h[1]) / 2, l[2]), look[0],
                     size=(h[0] - l[0], h[1] - l[1], h[2] - l[2]), mat=b[6], shape=b[7])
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
    D.motion("Screen", "flicker", (x, y, z + 5), light=lamp, rate=rate)


def _start(ch, area, kind, seed):
    D = Dresser(ch, area, kind, seed)
    D.p0, D.t0 = len(ch.props), len(ch.things)
    return D


def _done(D, **kw):
    return {"props": len(D.ch.props) - D.p0, "examines": len(D.ch.things) - D.t0, "skipped": D.skipped, **kw}


# ---------------- pieces (wall-local, back against the wall at v = 0) ----------------
def _counter(w, d=60, h=90, body="laminate", top="white"):
    return [B(w, d - 3, h - 4, body), B(w, d, 4, top, z=h - 4)]


def _table(w, d, h=74, top="wood", round=False, u=0.0, v=0.0):
    return [B(w, d, 3, top, u, v, h - 3, "cylinder" if round else "box"),
            B(6, 6, h - 5, "metal", u + w / 2 - 3, v + d / 2 - 3, 2, "cylinder"), B(w / 2, d / 2, 2, "metal", u + w / 4, v + d / 4)]


def _stool(u=0.0, v=0.0, h=45, r=36):
    return [B(r, r, 5, "dark", u, v, h - 5, "cylinder"), B(5, 5, h - 5, "metal", u + r / 2 - 2.5, v + r / 2 - 2.5, 0, "cylinder")]


def _chair(u=0.0, v=0.0, w=46, h=45, mat="fabric"):
    return [B(w, w, 6, mat, u, v, h - 6), B(w, 5, 40, mat, u, v, h), B(5, 5, h - 6, "metal", u + w / 2 - 2.5, v + w / 2 - 2.5)]


def _beam(n=3, mat="teal"):
    """Beam seating, 3 seats 177 x 60.5 x 84.5 cm, seats 44 cm high at 60.5 cm centres [B3]."""
    w = 177 if n == 3 else 60.5 * n - 4.5
    return [B(5, 50, 33, "metal", 8, 5), B(5, 50, 33, "metal", w - 13, 5), B(w - 10, 6, 5, "metal", 5, 27, 33),
            B(w - 6, 5, 40, mat, 3, 3, 44.5)] + [B(50, 48, 5, mat, w / 2 + (i - (n - 1) / 2) * 60.5 - 25, 8, 39) for i in range(n)]


def _sofa(w=200, d=85, mat="fabric"):
    return [B(w, d, 42, mat), B(w, 18, 40, mat, z=42), B(18, d - 18, 20, mat, 0, 18, 42), B(18, d - 18, 20, mat, w - 18, 18, 42)]


def _shelf(w, d, h, n=3, mat="metal", goods="cardboard", rng=None):
    """Two uprights, n shelves, goods on all but the top one."""
    p, gap = [B(4, d, h, mat), B(4, d, h, mat, w - 4)], (h - 12) / (n - 1)
    for i in range(n):
        z = 8 + i * gap
        p.append(B(w, d, 3, mat, z=z))
        if goods and i < n - 1:
            p.append(B((w - 10) * (rng.uniform(0.4, 0.9) if rng else 0.7), d - 8, min(35, gap - 8), goods, 5, 4, z + 3))
    return p


def _rack(k=1):
    """k 42U racks side by side, 60 x 107 x 199 cm each [B6], with a column of status lights."""
    return [b for i in range(k) for b in (B(60, 107, 199, "dark", 60 * i), B(2, 1, 110, "led", 60 * i + 50, 107, 60))]


def _bed(w=99, l=220, h=55, head="wood"):
    """Care bed 2.20 x 0.99 m [B4] (or a trolley), head to the wall: frame, deck, mattress, headboard."""
    return [B(w - 20, l - 40, h - 26, "metal", 10, 20), B(w, l, 8, "metal", 0, 0, h - 26),
            B(w - 4, l - 8, 18, "white", 2, 6, h - 18), B(w, 4, 55, head, 0, 0, h - 30)]


def _tv(w=110, h=65):
    """A low cabinet with a screen above it (the dresser adds its glow)."""
    return [B(w + 40, 45, 50, "wood"), B(w, 6, h, "screen", 20, 5, 95)]


def _plant(u=0.0):
    return [B(40, 40, 45, "dark", u + 10, 10, 0, "cylinder"), B(60, 60, 80, "green", u, 0, 45, "cylinder")]


# ---------------- dressers ----------------
def dress_ambulance(ch, area, seed=0, margin=10.0, stretcher=True, **opts):
    """SCDF ambulance patient compartment [B1]: stretcher centre-left, bench and oxygen right, attendant seat at the head.
    margin is tighter than elsewhere: the body is barely 2 m wide."""
    D = _start(ch, area, "ambulance", seed)
    A = D.area
    left, right = ("S", "N") if A.w >= A.d else ("W", "E")
    head = sorted([s for s in "SNWE" if s not in (left, right)], key=lambda s: any(o["side"] == s for o in A.openings))[0]
    _row(D, left, [("Cabinets", [B(206, 30, 62, "laminate", z=122), B(206, 1, 56, "glass", 0, 30, 125), B(60, 30, 80, "laminate")],
                    ("Drug-dose card taped to the drawers, its corners worn soft.", B(15, 1, 21, "paper", 20, 30, 45)))], margin=margin)
    if stretcher:  # power stretcher 2.06 x 0.58 m [B1]; the story's patient usually takes its place
        _row(D, left, [("Stretcher", [B(150, 40, 80, "metal", 28, 61), B(206, 58, 10, "white", 0, 52, 80)])], margin=margin)
    _row(D, right, [
        ("Oxygen", [B(14, 14, 90, "dark", 3, 3, 0, "cylinder"), B(14, 14, 90, "dark", 21, 3, 0, "cylinder"), B(40, 4, 6, "metal", 0, 0, 60)],
         ("Oxygen gauge. The needle sits at the half mark.", B(8, 4, 8, "white", 6, 17, 92))),
        ("Bench", [B(150, 45, 45, "fabric"), B(150, 8, 40, "fabric", 0, 0, 45), B(150, 35, 60, "laminate", 0, 0, 125)],
         ("Glove box on its bracket, the lid torn open along one side.", B(25, 12, 13, "white", 60, 36, 105)))], margin=margin)
    _row(D, head, [("Seat", _chair() + [B(40, 4, 34, "metal", 50, 0, 76), B(40, 23, 32, "dark", 50, 0, 110),  # LIFEPAK 15 [B1]
                                        B(26, 1, 15, "screen", 57, 23, 122), B(8, 2, 8, "led", 95, 0, 150)])], margin=margin)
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
                   ("Board", [B(120, 2, 90, "white", 0, 0, 100), B(120, 6, 3, "metal", 0, 0, 97)],
                    ("Shift roster. Names crossed out, the same names written in below.", B(30, 1, 20, "paper", 80, 2, 140)))])
    _row(D, w[1], [("Counter", _counter(180) + [B(50, 40, 30, "white", 110, 5, 90)],
                    ("Kettle. A ring of limescale where the water usually stops.", B(16, 16, 22, "metal", 30, 20, 90, "cylinder"))),
                   ("Lockers", [B(120, 50, 180, "metal"), B(1, 1, 170, "dark", 40, 50, 5), B(1, 1, 170, "dark", 80, 50, 5)])])
    tv = _row(D, w[2], [("TV", _tv()),
                        ("Radios", [B(70, 30, 90, "laminate"), B(60, 15, 8, "dark", 5, 5, 90)] + [B(6, 4, 18, "dark", 10 + 14 * i, 9, 98) for i in range(3)],
                         ("A radio left out of its charger, still switched on.", B(18, 6, 4, "dark", 48, 22, 90))),
                        ("Table", _chair(0, 15) + _table(120, 75, 74, "laminate", u=56))])
    if tv[0] is not None:
        _glow(D, *_xy(A, w[2], tv[0] + 75, 10), 125)
    _row(D, w[3], [("Boots", [B(30, 12, 30, "dark", 0, 5), B(30, 12, 30, "dark", 0, 20), B(30, 12, 30, "dark", 40, 5)])])
    cx, cy = A.centre()
    D.motion("Fan", "fan", (cx, cy, A.h - 35))
    _tube(D, *_xy(A, w[0], _len(A, w[0]) / 2, 120), 4000, 4.0, 500, flicker=True)
    _walk(D, w[0], _len(A, w[0]) * 0.2, _len(A, w[0]) * 0.8, 150, "manny", 70, 6)
    return _done(D)


def dress_ae_corridor(ch, area, seed=0, bay=250.0, **opts):
    """A&E corridor with curtained trolley bays [B2]: bays on the back wall, crash rail and seats on the other."""
    D = _start(ch, area, "ae_corridor", seed)
    A = D.area
    back = _walls(A)[0]
    front, L = {"S": "N", "N": "S", "W": "E", "E": "W"}[back], _len(A, back)
    n = int(L // bay)
    for i in range(n):  # trolley 2.06 x 0.58 m [B1], head to a bed-head panel; sharps bin in the first bay
        look = ("Sharps bin, filled almost to the line.", B(25, 15, 30, "yellow", 70, 0, 110)) if i == 0 else None
        D.skipped += not _put(D, back, i * bay + (bay - 58) / 2, "Trolley",
                              _bed(58, 206, 90, "metal") + [B(120, 8, 30, "white", -31, 0, 130),
                                                            B(42, 42, 200, "metal", 70, 40, 0, FAB_IV + "@wall")], look)
    for i in range(1, n):
        _curtain(D, back, i * bay, 10, i * bay, 290)
    _row(D, front, [("Seats", _beam(3), ("A queue ticket left on a seat, folded once.", B(6, 9, 0.5, "paper", 85, 25, 44))),
                    ("Wheelchair", [B(66, 98, 90, "metal", 0, 10, 0, FAB_WHEELCHAIR + "@wall")]),
                    ("Rail", [B(200, 4, 17, "laminate", 0, 0, 85)], ("Gel dispenser. Two presses for half a palm.", B(12, 10, 25, "white", 94, 0, 120))),
                    ("Board", [B(150, 4, 3, "metal", 0, 0, 97)],
                     ("Whiteboard of bays and initials. One row wiped with a thumb.", B(150, 2, 80, "white", 0, 0, 100))),
                    ("Rail", [B(200, 4, 17, "laminate", 0, 0, 85)]), ("Rail", [B(200, 4, 17, "laminate", 0, 0, 85)])], start=60)
    for f in (0.25, 0.5, 0.75):  # corridor night level is low [B2]
        _tube(D, *_xy(A, front, L * f, 120), 4000, 3.0, 500, flicker=f == 0.75)
    _walk(D, front, L * 0.15, L * 0.85, 140, "manny", 90, 2)       # a porter with an empty trolley
    _walk(D, back, L * 0.05, L * 0.4, 250, "quinn", 70, 5)         # a nurse along the bay fronts
    return _done(D)


def dress_resus_bay(ch, area, seed=0, **opts):
    """Resuscitation bay [B2]: services panel and monitor on the head wall, carts and supplies round the sides."""
    D = _start(ch, area, "resus_bay", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Pendant", [B(200, 25, 50, "white", 0, 0, 120), B(40, 20, 30, "dark", 150, 25, 160), B(30, 1, 20, "screen", 155, 45, 165)])],
         start=_len(A, w[0]) / 2 - 100)
    _row(D, w[1], [("Crash", [B(60, 45, 95, "red"), B(42, 24, 32, "dark", 9, 10, 95), B(28, 1, 16, "screen", 16, 34, 103)],
                    ("Crash cart. The seal tag on its drawers already snapped.", B(4, 1, 6, "yellow", 28, 45, 70))),
                   ("Supplies", [B(120, 40, 200, "laminate"), B(116, 1, 150, "glass", 2, 40, 40)]),
                   ("Drip", [B(55, 55, 4, "metal"), B(3, 3, 200, "metal", 26, 26, 4, "cylinder")])])
    _row(D, w[2], [("Sink", _counter(100, 60, 90, "laminate", "metal") + [B(40, 35, 2, "metal", 30, 12, 90)],
                    ("Gel dispenser, nearly empty. It coughs.", B(12, 10, 25, "white", 85, 0, 120))),
                   ("Ventilator", [B(50, 50, 100, "white"), B(30, 4, 25, "screen", 10, 50, 100)]),
                   ("Sharps", [B(30, 6, 4, "metal", 0, 0, 106)], ("Sharps bin, three-quarters full.", B(30, 15, 40, "yellow", 0, 0, 110)))])
    cx, cy = A.centre()
    D.lamp("Exam", (cx, cy, A.h - 10), 4500, 12.0, 450)  # examination 1000 lx [B2]
    _walk(D, w[1], _len(A, w[1]) * 0.2, _len(A, w[1]) * 0.7, 140, "quinn", 85, 2)
    _walk(D, w[2], _len(A, w[2]) * 0.3, _len(A, w[2]) * 0.8, 140, "manny", 75, 3)
    return _done(D)


def dress_clinic(ch, area, seed=0, part=None, **opts):
    """Outpatient clinic [B3]. part="consult" (default under 25 m2): desk, couch, sink, curtain; else the waiting hall."""
    D = _start(ch, area, "clinic", seed)
    A = D.area
    w = _walls(A)
    if (part or ("consult" if A.w * A.d < 250000 else "waiting")) == "consult":
        _row(D, w[0], [("Desk", [B(140, 70, 3, "laminate", 0, 0, 71), B(3, 66, 71, "laminate", 0, 2), B(40, 66, 71, "laminate", 100, 2),
                                 B(50, 20, 35, "dark", 45, 5, 74), B(46, 1, 28, "screen", 47, 25, 78)],
                        ("A box of tissues on the desk, one pulled halfway out.", B(24, 12, 9, "white", 10, 45, 74))),
                       ("Chairs", _chair() + _chair(56))])
        couch = _row(D, w[1], [("Couch", [B(190, 60, 60, "teal"), B(190, 50, 0.5, "paper", 0, 5, 60), B(40, 30, 20, "metal", 75, 62)]),
                               ("IV", [B(42, 42, 200, "metal", 0, 20, 0, FAB_IV + "@wall")]),
                               ("Sink", _counter(60, 50, 90) + [B(40, 35, 2, "metal", 10, 8, 90)])])
        if couch[0] is not None:
            _curtain(D, w[1], couch[0], 110, couch[0] + 190, 110)
        _row(D, w[2], [("BP", [B(45, 45, 100, "laminate")],
                        ("Blood-pressure machine, its print-out still curled.", B(35, 30, 25, "white", 5, 5, 100))),
                       ("Bin", [B(30, 30, 45, "dark", 0, 0, 0, "cylinder")]), ("Cabinet", [B(80, 40, 180, "laminate")])])
        D.lamp("Exam", A.centre() + (A.h - 10,), 4000, 10.0, 400)  # exam area 1000 lx [B3]
        return _done(D, part="consult")
    _row(D, w[0], [("Reception", [B(50, 45, 45, "fabric", 95, 10), B(240, 70, 105, "laminate", 0, 100), B(240, 2, 30, "glass", 0, 168, 105)]),
                   ("Screen", [B(10, 8, 10, "metal", 60, 0, 250)],
                    ("Queue screen. The numbers are not called in order.", B(130, 8, 75, "screen", 0, 0, 175)))])
    _row(D, w[1], [("Seats", [B(236, 78, 127, "metal", 0, 0, 0, FAB_BENCH + "@wall")]), ("Seats", _beam(3)),
                   ("Pamphlets", [B(60, 30, 150, "metal")], ("Pamphlet rack. Falls, diabetes, a kidney drawn smiling.", B(56, 4, 30, "paper", 2, 30, 100)))])
    _row(D, w[2], [("Seats", _beam(3)), ("Wheelchair", [B(66, 98, 90, "metal", 0, 10, 0, FAB_WHEELCHAIR + "@wall")]),
                   ("BP", [B(60, 70, 110, "laminate"), B(45, 45, 45, "teal", 70, 20)],
                    ("Blood-pressure kiosk, a print-out still curled in the slot.", B(30, 20, 15, "white", 15, 50, 110))),
                   ("Water", [B(32, 36, 100, "white"), B(26, 26, 40, "blue", 3, 5, 100, "cylinder")])])
    for s in w[:2]:  # waiting area 200 lx [B3]
        D.lamp("Light", _xy(A, s, _len(A, s) / 2, 200) + (A.h - 10,), 4500, 5.0, 700)
    _walk(D, w[1], _len(A, w[1]) * 0.1, _len(A, w[1]) * 0.6, 120, "quinn", 45, 6)   # an old patient with her folder
    _walk(D, w[2], _len(A, w[2]) * 0.3, _len(A, w[2]) * 0.8, 130, "manny", 70, 4)   # a helper with an umbrella
    return _done(D, part="waiting")


def dress_care_lounge(ch, area, seed=0, **opts):
    """Nursing-home lounge [B4]: the upright piano, visiting sofas, wall TV, geriatric chairs, tea trolley, handrails."""
    D = _start(ch, area, "care_lounge", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Piano", [B(153, 40, 121, "dark"), B(153, 21, 10, "dark", 0, 40, 64), B(122, 16, 2, "white", 15.5, 42, 74),
                              B(76, 36, 48, "dark", 38.5, 80)],  # 1.21 x 1.53 x 0.61 m [B4], and its bench
                    ("Piano. One key stays down after you lift your finger.", B(2, 14, 1, "white", 70, 44, 76))),
                   ("Sofa", _sofa(200, 85)),
                   ("Photos", [B(100, 4, 4, "wood", 0, 0, 96)], ("Birthday photo board. Paper hats on everyone, the nurse too.", B(100, 2, 70, "paper", 0, 0, 100)))])
    geri = [B(70, 90, 45, "teal"), B(70, 20, 65, "teal", 0, 0, 45), B(10, 70, 20, "teal", 0, 20, 45), B(10, 70, 20, "teal", 60, 20, 45)]
    tv = _row(D, w[1], [("TV", _tv()), ("Recliner", geri, ("A lap blanket, hand-knitted, folded over the arm.", B(10, 40, 6, "fabric", 0, 30, 65))),
                        ("Recliner", geri)])
    if tv[0] is not None:
        _glow(D, *_xy(A, w[1], tv[0] + 75, 10), 125)
    _row(D, w[2], [("Logbook", [B(60, 40, 75, "wood")], ("Visiting log. The same handwriting most Sundays.", B(30, 22, 3, "paper", 15, 10, 75))),
                   ("Trolley", [B(80, 45, 3, "metal", 0, 0, 85), B(80, 45, 3, "metal", 0, 0, 40), B(3, 45, 85, "metal"), B(3, 45, 85, "metal", 77)]),
                   ("Sofa", _sofa(160, 85))])
    _row(D, w[3], [("Rail", [B(200, 6, 5, "wood", 0, 0, 85)]), ("Wheelchair", [B(66, 98, 90, "metal", 0, 12, 0, FAB_WHEELCHAIR + "@wall")]),
                   ("Rail", [B(200, 6, 5, "wood", 0, 0, 85)])])  # 800-1000 mm [B4]
    for f in (1 / 3, 2 / 3):
        p = (A.x0 + A.w * f, A.centre()[1]) if A.w >= A.d else (A.centre()[0], A.y0 + A.d * f)
        D.motion("Fan", "fan", p + (A.h - 35,), phase=f)
        D.lamp("Light", p + (A.h - 10,), 3000, 5.0, 600)  # day lounge 200 lx, about 3000 K [B4]
    _walk(D, w[0], _len(A, w[0]) * 0.15, _len(A, w[0]) * 0.7, 160, "quinn", 50, 8)   # a volunteer
    _walk(D, w[2], _len(A, w[2]) * 0.2, _len(A, w[2]) * 0.8, 150, "manny", 70, 4)    # an aide with the tea
    return _done(D)


def dress_care_room(ch, area, seed=0, **opts):
    """Resident's room [B4]: care beds head to the wall with 1 m between, lockers, wardrobe, privacy curtain."""
    D = _start(ch, area, "care_room", seed)
    A = D.area
    w = _walls(A)
    bed = _bed() + [B(45, 45, 75, "laminate", 105)]
    us = _row(D, w[0], [("Bed", bed, ("Bed-end card. The name in marker, written large.", B(30, 1, 12, "white", 35, 220, 45))), ("Bed", bed)], start=30, gap=100)
    if None not in us:
        _curtain(D, w[0], (us[0] + 150 + us[1]) / 2, 10, (us[0] + 150 + us[1]) / 2, 230)
    _row(D, w[1], [("Bed", bed, ("Bedside locker. A comb, a mandarin, a hearing-aid case.", B(30, 20, 8, "white", 112, 10, 75))), ("Bed", bed)],
         start=30, gap=100)
    _row(D, w[2], [("Wardrobe", [B(80, 55, 190, "wood")], ("A family photo taped inside the wardrobe door.", B(15, 1, 20, "paper", 30, 55, 120))),
                   ("Commode", [B(50, 50, 45, "white"), B(50, 5, 40, "white", 0, 0, 45)]),
                   ("Rail", [B(150, 6, 5, "wood", 0, 0, 85)])])
    D.lamp("Light", A.centre() + (A.h - 10,), 3000, 3.0, 500)  # corridors and rooms dim at night [B4]
    _walk(D, w[0], _len(A, w[0]) * 0.15, _len(A, w[0]) * 0.6, 258, "quinn", 50, 8)
    return _done(D)


def dress_front_counter(ch, area, seed=0, **opts):
    """Aegis service centre, "the Front" [B5]: kiosk at the door, numbered counters, beam seats, queue screens."""
    D = _start(ch, area, "front_counter", seed)
    A = D.area
    w = _walls(A)
    desk = [B(50, 45, 45, "fabric", 65, 8), B(180, 70, 105, "laminate", 0, 110), B(180, 2, 30, "glass", 0, 178, 105),
            B(40, 4, 25, "screen", 70, 110, 190)]  # standing counter 1.05 m, acrylic lip, number screen [B5]
    us = _row(D, w[0], [("Counter", desk),
                        ("Counter", desk, ("A 'Counter closed' sign, the acrylic scratched from being moved.", B(30, 10, 20, "glass", 75, 140, 105))),
                        ("Counter", desk, ("Survey tablet on a stand. Four faces, from smiling to not.", B(20, 12, 25, "screen", 140, 150, 105)))], start=200)
    for u in [u for u in us if u is not None]:  # counter downlights, about 4000 K [B5]
        D.lamp("Downlight", _xy(A, w[0], u + 90, 140) + (A.h - 10,), 4000, 5.0, 400)
    _row(D, w[3], [("Kiosk", [B(46, 36, 6, "metal")], ("Ticket kiosk. The paper roll shows through a crack in the casing.", B(46, 36, 137, "white", 0, 0, 6)))])
    _row(D, w[1], [("Seats", _beam(3), ("A dropped ticket. Someone has crossed out the estimate in pen.", B(6, 9, 0.5, "paper", 85, 25, 44))),
                   ("Screen", [B(200, 8, 115, "screen", 0, 0, 170)]), ("Pillar", [B(40, 40, 120, "white")])], start=150)
    _row(D, w[2], [("Brand", [B(400, 10, 250, "laminate")]), ("Seats", _beam(3))], start=150)
    D.lamp("Light", A.centre() + (A.h - 10,), 4000, 6.0, 1200)  # waiting 200 lx [B5]
    _walk(D, w[0], _len(A, w[0]) * 0.15, _len(A, w[0]) * 0.6, 82, "quinn", 80, 5)     # staff swapping counters
    _walk(D, w[1], _len(A, w[1]) * 0.2, _len(A, w[1]) * 0.7, 150, "manny", 60, 6)     # a customer holding a box
    _walk(D, w[3], _len(A, w[3]) * 0.1, _len(A, w[3]) * 0.3, 200, "quinn", 60, 8)     # the greeter
    return _done(D)


def dress_office_floor(ch, area, seed=0, **opts):
    """Open-plan floor at night [B6]: review booths on the core wall (one still lit), desks, a cleaner, a guard."""
    D = _start(ch, area, "office_floor", seed)
    A = D.area
    w = _walls(A)
    booth = [B(5, 180, 165, "fabric"), B(5, 180, 165, "fabric", 175), B(170, 75, 3, "laminate", 5, 0, 72),
             B(170, 3, 72, "laminate", 5, 0), B(110, 20, 35, "dark", 35, 10, 75), B(50, 50, 45, "fabric", 65, 100)]  # 1.8 m booths [B6]
    us = _row(D, w[0], [("Booth", booth, ("A sticky note on the monitor: a time, and a tick beside it.", B(8, 1, 8, "paper", 40, 30, 95))),
                        ("Booth", booth, ("A lanyard hung over the monitor, its card turned to the screen.", B(6, 2, 30, "blue", 120, 30, 80))),
                        ("Booth", booth)])
    if us[-1] is not None:  # one booth still occupied: its monitors' blue spill
        _glow(D, *_xy(A, w[0], us[-1] + 90, 60), 110, 7000, 1.5, 250, 10)
    desk = [B(140, 70, 3, "laminate", 0, 0, 72), B(4, 70, 72, "metal"), B(4, 70, 72, "metal", 136), B(140, 4, 120, "fabric", 0, 70),
            B(55, 20, 35, "dark", 40, 10, 75)]  # seated-privacy panel 1.07-1.37 m [B6]
    _row(D, w[1], [("Desk", desk, ("Kopi in a paper cup. Cold, with a skin on it.", B(8, 8, 11, "white", 110, 20, 75, "cylinder"))), ("Desk", desk)])
    _row(D, w[2], [("Cart", [B(90, 50, 100, "yellow")])])
    _row(D, w[3], [("Exit", [B(35, 2, 15, "led", 0, 0, 230)])])
    _tube(D, *_xy(A, w[1], _len(A, w[1]) * 0.3, 160), 4000, 4.0, 450)  # occupancy pools with dark between [B6]
    _tube(D, *_xy(A, w[0], _len(A, w[0]) * 0.75, 250), 4000, 3.0, 450, flicker=True)
    _walk(D, w[1], _len(A, w[1]) * 0.1, _len(A, w[1]) * 0.9, 150, "manny", 75, 3)   # the guard on rounds
    _walk(D, w[2], _len(A, w[2]) * 0.2, _len(A, w[2]) * 0.7, 140, "quinn", 45, 9)   # the cleaner
    return _done(D)


def dress_pantry(ch, area, seed=0, **opts):
    """Office pantry [B7]: 0.9 m counter with the sink mid-run, tall fridge, water dispenser, a round table."""
    D = _start(ch, area, "pantry", seed)
    A = D.area
    w = _walls(A)
    run = min(330.0, _len(A, w[0]) - 20)
    us = _row(D, w[0], [("Counter", _counter(run, 60, 90, "white", "laminate") + [
        B(50, 40, 2, "metal", run / 2 - 25, 10, 90), B(run, 35, 70, "white", 0, 0, 150), B(run, 1, 60, "glass", 0, 0, 90),
        B(50, 40, 30, "dark", run - 70, 5, 90), B(30, 40, 40, "dark", 20, 5, 90), B(16, 16, 22, "metal", run - 110, 25, 90, "cylinder")],
        ("Mugs from old company events, the logo a little different on each.", B(40, 10, 10, "white", 60, 25, 90)))])
    _row(D, w[1], [("Fridge", [B(60, 70, 180, "white")], ("Fridge clean-out notice, dated Friday. Unlabelled food goes.", B(21, 1, 30, "paper", 20, 70, 120))),
                   ("Water", [B(32, 36, 100, "white"), B(26, 26, 40, "blue", 3, 5, 100, "cylinder")])])
    _row(D, w[2], [("Table", _stool(0, 22) + _table(80, 80, 74, "white", True, 46) + _stool(136, 22),
                    ("A communal Milo tin. The scoop is buried somewhere inside.", B(12, 12, 16, "green", 80, 30, 74, "cylinder"))),
                   ("Bin", [B(35, 35, 60, "dark", 0, 0, 0, "cylinder")])])
    if us[0] is not None:  # under-cabinet strip, about 3500 K [B7]
        D.lamp("Strip", _xy(A, w[0], us[0] + run / 2, 30) + (145,), 3500, 2.0, 250)
    _walk(D, w[0], 60, run, 110, "quinn", 60, 6)
    return _done(D)


def dress_key_room(ch, area, seed=0, **opts):
    """Server/key room [B6]: 42U rack rows, cooling unit, key cabinet, workbench, a card reader by the door."""
    D = _start(ch, area, "key_room", seed)
    A = D.area
    w = _walls(A)
    racks = _row(D, w[0], [("Racks", _rack(3))])
    _row(D, w[1], [("Racks", _rack(2)), ("Cooling", [B(80, 60, 190, "white"), B(60, 1, 40, "dark", 10, 60, 120)])])
    _row(D, w[2], [("Keys", [B(70, 12, 4, "metal", 0, 0, 96)], ("Key cabinet. One hook empty, its tag still hanging.", B(60, 12, 80, "glass", 5, 0, 100))),
                   ("Bench", [B(120, 60, 3, "laminate", 0, 0, 72), B(40, 55, 70, "metal", 80, 2), B(40, 30, 30, "dark", 20, 10, 75)],
                    ("A drawer key left in the lock, the fob still swinging.", B(4, 1, 6, "metal", 98, 57, 55))),
                   ("Suppression", [B(35, 35, 150, "red", 0, 0, 0, "cylinder")]), ("Sign", [B(40, 1, 30, "white", 0, 0, 150)])])
    _beside_door(D, "Reader", [B(12, 2, 2, "metal", 0, 0, 80)], ("Card reader. The light is red.", B(8, 2, 12, "dark", 2, 0, 84)))  # 0.9 m [B6]
    if racks[0] is not None:
        _glow(D, *_xy(A, w[0], racks[0] + 50, 120), 120, 6500, 0.6, 200, 2)
    _tube(D, *A.centre(), 5000, 4.0, 500)
    return _done(D)


def dress_lab(ch, area, seed=0, **opts):
    """AI/robotics lab [B8]: standing benches with ESD mats, a rack wall, a fenced test area with two cradle docks."""
    D = _start(ch, area, "lab", seed)
    A = D.area
    w = _walls(A)
    bench = [B(180, 76, 4, "white", 0, 0, 85), B(4, 72, 85, "metal", 0, 2), B(4, 72, 85, "metal", 176, 2),
             B(180, 25, 4, "white", 0, 0, 130), B(160, 60, 0.5, "blue", 10, 8, 89), B(55, 20, 35, "dark", 20, 5, 89.5)]  # 0.76 x 0.89 m [B8]
    _row(D, w[0], [("Bench", bench, ("Calibration sticker on the scope. The due date has passed.", B(40, 30, 20, "dark", 120, 10, 89.5))),
                   ("Bench", bench), ("Bench", bench)])
    _row(D, w[1], [("Racks", _rack(2))])
    dock = _row(D, w[2], [("Cradle", [B(4, 250, 120, "metal"), B(220, 4, 120, "metal", 0, 250), B(114, 41, 40, "white", 20, 5),
                                      B(114, 41, 40, "white", 150, 5), B(4, 1, 3, "led", 75, 46, 30)],  # dock 1.14 x 0.414 x 0.403 m [B8]
                           ("Scuff marks along the cradle's lip, all at one height.", B(114, 2, 5, "dark", 150, 46, 30)))])
    if dock[0] is not None:  # the charge LED blinking
        _glow(D, *_xy(A, w[2], dock[0] + 77, 55), 30, 6500, 0.4, 120, 1.5)
    for f in (0.3, 0.7):  # 500 lx at about 5000 K [B8]
        _tube(D, *_xy(A, w[0], _len(A, w[0]) * f, 250), 5000, 6.0, 700)
    _walk(D, w[0], _len(A, w[0]) * 0.1, _len(A, w[0]) * 0.6, 150, "quinn", 70, 6)
    return _done(D)


def dress_warehouse(ch, area, seed=0, **opts):
    """Basement returns/service level [B8]: dock door, longspan shelving, pallets, inspection table, parked forklift."""
    D = _start(ch, area, "warehouse", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Shelving", _shelf(180, 60, 200, 3, "orange", rng=D.rng)) for _ in range(2)])  # 2.0 x 1.8 x 0.6 m bays [B8]
    _row(D, w[1], [("Dock", [B(15, 15, 100, "yellow", 0, 20, 0, "cylinder"), B(300, 8, 300, "metal", 40), B(15, 15, 100, "yellow", 365, 20, 0, "cylinder"),
                             B(380, 10, 0.5, "yellow", 0, 150)]),
                   ("Forklift", [B(100, 200, 110, "orange"), B(80, 10, 220, "metal", 10, 200), B(90, 90, 10, "dark", 5, 20, 210)],
                    ("A forklift parked, the key still in it.", B(4, 2, 8, "dark", 50, 100, 110)))])
    _row(D, w[2], [("Table", [B(180, 80, 4, "metal", 0, 0, 86), B(5, 75, 86, "metal", 0, 2), B(5, 75, 86, "metal", 175, 2), B(20, 8, 15, "dark", 30, 30, 90)],
                    ("Returns tag. Under 'reason', a sentence started and crossed out.", B(8, 12, 0.5, "paper", 100, 30, 90))),
                   ("Pallet", [B(120, 100, 15, "wood"), B(110, 90, 80, "cardboard", 5, 5, 15)],  # 1.2 x 1.0 m (est.) [B8]
                    ("Barcode label half peeled, an older one showing underneath.", B(15, 1, 10, "white", 50, 95, 50)))])
    for f in (0.25, 0.5, 0.75):  # high-bays, about 200 lx [B8]
        _tube(D, *_xy(A, w[0], _len(A, w[0]) * f, A.d / 3 if w[0] in "NS" else A.w / 3), 4500, 6.0, 900, flicker=f == 0.75)
    _walk(D, w[2], _len(A, w[2]) * 0.05, _len(A, w[2]) * 0.4, 150, "quinn", 60, 8)   # a technician scanning returns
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
    _row(D, end, [("Screen", [B(221, 6, 125, "dark", 0, 0, 95), B(200, 1, 115, "screen", 10, 6, 100), B(180, 45, 75, "wood", 20, 0)],
                   ("A basket of HDMI dongles. None of them the right one.", B(25, 18, 8, "dark", 150, 15, 75)))])  # 2.5 m diagonal [B9]
    _row(D, long_, [("Whiteboard", [B(180, 4, 4, "metal", 0, 0, 86)],
                     ("Whiteboard. An old diagram, wiped, still there at an angle.", B(180, 2, 100, "white", 0, 0, 90))),
                    ("Chairs", _chair(0, 0, 50, 45, "dark") + _chair(60, 0, 50, 45, "dark")), ("Plant", _plant())])
    _beside_door(D, "Panel", [B(26, 2, 2, "metal", 0, 0, 136)], ("Booking panel by the door. It says In use.", B(20, 2, 14, "screen", 3, 0, 140)))
    if table:  # 10 seats: 2.4-3.0 x 1.07-1.22 m [B9]
        tw, td = (280, 115) if A.w >= A.d else (115, 280)
        cx, cy = A.centre()
        _at(D, "Table", cx - tw / 2, cy - td / 2, [B(tw, td, 4, "wood", 0, 0, 70), B(tw * 0.6, td * 0.3, 70, "dark", tw * 0.2, td * 0.35),
                                                    B(25, 25, 5, "dark", tw / 2 - 12.5, td / 2 - 12.5, 74)])
    for s in (end, long_):  # about 500 lx at 4000 K [B9]
        D.lamp("Light", _xy(A, s, _len(A, s) / 2, 150) + (A.h - 10,), 4000, 6.0, 500)
    return _done(D)


def dress_mediation(ch, area, seed=0, table=False, **opts):
    """Mediation room [B9]: soft armchairs, sideboard with tissues, water jug, plant, a warm dimmed floor lamp.
    table=True also sets the 1.5 m round table in the middle (skipped if the story has something there)."""
    D = _start(ch, area, "mediation", seed)
    A = D.area
    w = _walls(A)
    _row(D, w[0], [("Sideboard", [B(140, 45, 80, "wood"), B(90, 3, 60, "green", 25, 0, 130)],
                    ("A tissue box, the top one already pulled up.", B(24, 12, 9, "white", 20, 15, 80))),
                   ("Armchair", _sofa(75, 75))])
    lamp = _row(D, w[1], [("Lamp", [B(30, 30, 3, "dark", 5, 5), B(3, 3, 150, "metal", 18.5, 18.5, 3, "cylinder"), B(40, 40, 30, "paper", 0, 0, 150, "cylinder")]),
                          ("Armchair", _sofa(75, 75)),
                          ("SideTable", [B(45, 45, 55, "wood")], ("A water jug, sweating onto a folded napkin.", B(12, 12, 25, "glass", 16, 16, 55, "cylinder")))])
    _row(D, w[2], [("Plant", [B(60, 60, 80, "green", 0, 0, 45, "cylinder")],
                    ("A plant someone waters. The soil is still dark.", B(40, 40, 45, "dark", 10, 10, 0, "cylinder")))])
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
    _row(D, w[0], [("SofaBed", _sofa(200, 90), ("A jacket folded over the armrest, something heavy in one pocket.", B(18, 40, 8, "dark", 0, 30, 62))),
                   ("SideTable", [B(45, 45, 55, "wood"), B(24, 12, 9, "white", 5, 5, 55), B(7, 15, 1, "dark", 32, 20, 55)])])  # tissues; a phone face down
    _row(D, w[1], [("Kitchenette", _counter(180, 60, 90, "wood", "laminate") + [
        B(16, 16, 22, "metal", 20, 20, 90, "cylinder"), B(50, 40, 30, "white", 110, 5, 90), B(25, 15, 18, "metal", 60, 10, 90)],
        ("Half-drunk tea, the bag still in the cup.", B(9, 9, 10, "white", 165, 25, 90, "cylinder"))),
                   ("Guestbook", [B(40, 35, 105, "wood")], ("A guestbook open on a stand. The pen is a good one.", B(30, 22, 3, "paper", 5, 6, 105)))])
    _row(D, w[2], [("Console", [B(100, 40, 75, "wood"), B(20, 20, 30, "glass", 40, 10, 75, "cylinder"), B(40, 40, 35, "red", 30, 0, 105, "cylinder"),
                                B(100, 3, 70, "green", 0, 0, 120)]),  # flowers under a nature print [B10]
                   ("Plinth", [B(40, 40, 100, "wood")], ("Glass artwork in the light. A leaf caught inside it.", B(30, 8, 45, "glass", 5, 16, 100))),
                   ("Armchair", _sofa(75, 75))])
    _row(D, w[3], [("Clock", [B(30, 4, 30, "white", 0, 0, 190, "cylinder")])])
    D.lamp("Light", A.centre() + (A.h - 10,), 2700, 3.0, 500)  # dimmable top light, about 2700 K [B10]
    D.lamp("Lamp", _xy(A, w[0], 230, 30) + (120,), 2700, 2.0, 300)
    _walk(D, w[2], _len(A, w[2]) * 0.1, _len(A, w[2]) * 0.9, 105, "quinn", 45, 10)   # family taking turns
    return _done(D)


DRESSERS = {
    "ambulance": dress_ambulance, "crew_room": dress_crew_room, "ae_corridor": dress_ae_corridor,
    "resus_bay": dress_resus_bay, "clinic": dress_clinic, "care_lounge": dress_care_lounge, "care_room": dress_care_room,
    "front_counter": dress_front_counter, "office_floor": dress_office_floor, "pantry": dress_pantry,
    "key_room": dress_key_room, "lab": dress_lab, "warehouse": dress_warehouse, "meeting": dress_meeting,
    "mediation": dress_mediation, "farewell": dress_farewell,
}
