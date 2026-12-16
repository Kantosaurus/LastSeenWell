"""Real-world set dressing for chapter rooms: dress(ch, room_or_ground_name, kind, seed=0).

Kinds come from design/art/location-references.md (homes and public places in sets_a.py, work and
care places in sets_b.py). Each dresser adds props to real proportions along the walls, a few things to
look at (examine), and signs of life (walkers, fans, birds, buses, trains, flickering tubes), and never
puts anything where the story already has something (see keep_clear in sets_common.py).
"""
from sets_a import DRESSERS as _A, signature
from sets_b import DRESSERS as _B

DRESSERS = {**_A, **_B}


def dress(ch, area, kind, seed=0, **opts):
    """kind "bare": only the place's own signature things (places.py), no set dresser."""
    if kind != "bare" and kind not in DRESSERS:
        raise ValueError(f"dress: kind {kind!r}; use one of {sorted(DRESSERS)} or 'bare'")
    signature(ch, area, high=False)
    done = DRESSERS[kind](ch, area, seed=seed, **opts) if kind != "bare" else {}
    signature(ch, area, high=True)
    table_chairs(ch, area, seed)
    wall_decor(ch, area, seed)
    crowd(ch, area, CROWD.get(kind, 0) + CROWD_PLACES.get((ch.rooms.get(area) or ch.grounds.get(area) or {}).get("place"), 0), seed)
    return done


def table_chairs(ch, area, seed=0):
    """Chairs at the story's tables in the area that have no seat within 80 cm (a bare table read as a counter): two
    along each long side of a long table, one of a short one, wherever the story leaves room."""
    import re
    from sets_a import OPP, _begin, _model, _put, _sq, _stool
    from sets_common import story_points
    D = _begin(ch, area, "chairs", seed, {}, 15.0)
    A = D.area
    near = lambda p, x0, y0, x1, y1: p["lo"][0] < x1 + 80 and p["hi"][0] > x0 - 80 and p["lo"][1] < y1 + 80 and p["hi"][1] > y0 - 80
    for n, q in list(ch.props.items()):
        (x0, y0, _), (x1, y1, z1) = q["lo"], q["hi"]
        if "_" in n or not re.search("Table|Desk", n) or not 60 <= z1 <= (80 if "Desk" in n else 110) or not (A.x0 <= x0 and x1 <= A.x1 and A.y0 <= y0 and y1 <= A.y1):   # a higher desk is a counter
            continue
        if any(re.search(r"Chair|Seat|Bench|Sofa", m) and near(p, x0, y0, x1, y1) for m, p in ch.props.items()):   # a stool is under the sink
            continue
        D.story = [b for b in story_points(ch, (f"{area}_Sig", n))      # the table and what stands on it are what they sit up to
                   if not (x0 <= (b[0] + b[2]) / 2 <= x1 and y0 <= (b[1] + b[3]) / 2 <= y1)]
        wide, made = x1 - x0 >= y1 - y0, D.count
        spot = lambda side, t: ((x0 + (x1 - x0) * t, y0 - 32 if side == "S" else y1 + 32) if side in "NS" else
                                (x0 - 32 if side == "W" else x1 + 32, y0 + (y1 - y0) * t))
        desk = "Desk" in n   # a desk is one seat, on the first long side the story leaves free
        seat = (lambda xy, f: _stool(*xy, f, mat="green")) if "Hawker" in n else (lambda xy, f: [_model("chair", _sq(*xy, 60, 60), f)])   # a hawker table's stools on poles
        for side in ("S", "N") if wide else ("W", "E"):
            for t in (0.28, 0.72) if max(x1 - x0, y1 - y0) >= 150 and not desk else (0.5,):
                _put(D, "TableChair", seat(spot(side, t), OPP[side]))
            if desk and D.count > made:
                break
        for side in ("W", "E") if wide and D.count == made else ("S", "N") if D.count == made else ():   # crowded: the ends
            _put(D, "TableChair", seat(spot(side, 0.5), OPP[side]))


# What hangs on a room's bare walls: (kind, bottom height cm). Each family has its own photos on every visit (Leo's
# Shanghai trip, Rhea's beaches), the Chinese families a 福 diamond and a scroll too; a kitchen takes its clock and one
# picture. Work and care places have their clocks, notice boards and posters (the F.A.S.T. stroke poster in every
# ambulance station and clinic; Aegis advertises itself in its own rooms).
_CLOCK, _BOARD = ("wall_clock", 192), ("noticeboard", 118)
DECOR = {
    "leo": (("photo_bund", 132), ("photo_alps", 132), ("frame_tall", 110), ("fu", 138), ("scroll", 72), _CLOCK),
    "rhea": (("photo_bay", 132), ("photo_sunrise", 132), ("frame_wide", 130), ("fu", 138), _CLOCK),
    "doyle": (("photo_alps", 132), ("frame_oval", 140), _CLOCK),
    "vance": (("frame_tall", 110), ("frame_wide", 130), ("photo_bund", 132)),
    "care": (("poster_fast", 112), ("poster_hands", 112), _CLOCK, _BOARD, ("photo_bay", 132)),   # not frame_wide: its yellow-blue print by a board reads as two boards
    "crew": (("poster_fast", 112), _CLOCK, _BOARD, _BOARD),
    "aegis": (("poster_aegis", 112), ("poster_fidelity", 112), _CLOCK, ("photo_alps", 132), ("frame_wide", 130), _BOARD),
    "farewell": (("photo_sunrise", 132), ("photo_bay", 132), ("frame_wide", 130), ("poster_aegis", 112)),
}


def _decor_pool(place, room):
    """(items, most to hang) for a room of `place`, or None for a bare one."""
    if place in ("jcd_ambulance", "continuity_station", "station_bench", "wren_stall", "aegis_b1", "rhea_corridor") or not room.get("ceiling"):
        return None   # a vehicle, a platform, a stall, the control room's screen wall, a common corridor
    family = place.split("_")[0]
    if family in ("leo", "rhea", "doyle", "vance"):
        if place.endswith("_kitchen"):
            return [_CLOCK] + [i for i in DECOR[family] if i[0] in ("fu", "photo_bund", "photo_sunrise", "photo_alps")][:1], 2
        return list(DECOR[family]), 6
    if place == "aegis_farewell":
        return list(DECOR["farewell"]), 6
    if place in ("aegis_clinic", "st_annes", "hospital_corridor"):
        return list(DECOR["care"]), 6
    if place.startswith("jcd_"):
        return list(DECOR["crew"]), 6
    if place.startswith("aegis_"):
        return list(DECOR["aegis"]), 6
    return None


def wall_decor(ch, area, seed=0):
    """Pictures, posters, a clock and a notice board on the room's bare walls at eye height (DECOR): one per 4 m of
    wall, each DECOR entry once, clear of doorways, windows, door swings, light switches and anything
    already on the wall. Returns how many went up."""
    import random, zlib
    from sets_a import MODELS, OPP, _begin, _fp, _len, _model, _noticeboard, _put_high
    r = ch.rooms.get(area)
    got = r and _decor_pool(r.get("place") or "", r)
    if not got:
        return 0
    pool, most = got
    D = _begin(ch, area, "decor", seed, {})
    A, rng = D.area, random.Random(zlib.crc32(r["place"].encode()))   # the same place looks the same in every chapter
    if pool[0] != _CLOCK:
        rng.shuffle(pool)
    hung = ch.__dict__.setdefault("decor_hung", set())   # a photo hangs in one room of the flat, not in the hall too
    pool = [i for i in pool if i[0] not in hung]
    sides = list("NSEW")
    rng.shuffle(sides)
    holes = [(o["side"], o["a"] - 35, o["b"] + 35) for o in A.openings] + [
        (w["side"], w["a"] - 20, w["b"] + 20) for w in ch.windows if w["room"] == area]
    made = 0
    for side in sides:
        L = _len(A, side)
        n = 0 if L < 200 else min(3, int((L - 100) // 400) + 1)
        lo_w = A.x0 if side in "NS" else A.y0
        for k in range(n):
            if made >= most:
                break
            for item in list(pool):
                what, z = item
                w, d, h = (90, 3, 60) if what == "noticeboard" else MODELS[what][1]
                for off in (0, -60, 60, -120, 120):
                    u = (k + 0.5) / n * L - w / 2 + off
                    if u < 30 or u + w > L - 30 or any(s == side and a < lo_w + u + w and lo_w + u < b for s, a, b in holes):
                        continue
                    fp = _fp(A, side, u, w, d, 0.5)
                    cx, cy = (fp[0] + fp[2]) / 2, (fp[1] + fp[3]) / 2
                    if any(((cx - x) ** 2 + (cy - y) ** 2) ** 0.5 < dr["width"] + 40 for dr in ch.doors.values() for x, y in [dr["hinge"]]):
                        continue
                    pad = [fp[0] - 30, fp[1] - 30, fp[2] + 30, fp[3] + 30]   # room to breathe beside what already hangs there
                    if any(p["lo"][0] < pad[2] and pad[0] < p["hi"][0] and p["lo"][1] < pad[3] and pad[1] < p["hi"][1] and
                           p["lo"][2] < z + h + 20 and z - 20 < p["hi"][2] for p in ch.props.values()):
                        continue
                    parts = _noticeboard(fp, side, z, h) if what == "noticeboard" else [_model(what, fp, OPP[side], z)]
                    if _put_high(D, "Decor" + what.title().replace("_", ""), parts, side):
                        made += 1
                        pool.remove(item)   # each entry once: a room that wants two boards lists two
                        if what.startswith(("photo", "frame", "fu", "scroll", "wall_clock")):
                            hung.add(what)
                        break
                else:
                    continue
                break
    return made


# Public places are never empty: people crossing them besides those the set dresser already put in (each is a full
# MetaHuman from the shared faces, so a few). Homes keep to the family.
CROWD = {"front_counter": 2, "office_floor": 2, "crew_room": 1, "wake": 2, "hawker": 3, "care_lounge": 2, "pantry": 1,
         "lab": 1, "ae_corridor": 2, "hdb_corridor": 1, "car_park": 1, "clinic": 2, "mrt_platform": 3, "getai": 3,
         "farewell": 1, "columbarium": 2, "street": 2, "void_deck": 2, "phone_stall": 1}
CROWD_PLACES = {"mall": 4, "jcd_hq_corridor": 2, "aegis_returns": 1, "station_bench": 2, "aegis_office": 1}


def crowd(ch, area, n, seed=0):
    """n people walking straight paths across the area, to and fro, each path clear of the story and the props
    (sampled every 50 cm). Returns how many found a path."""
    from sets_common import Dresser, keep_clear
    if n <= 0:
        return 0
    D = Dresser(ch, area, "crowd", seed)
    A, rng, made = D.area, D.rng, 0
    clear = lambda x, y: keep_clear(ch, A, (x - 30, y - 30, 0), (x + 30, y + 30, 1), 15)
    for _ in range(n * 12):
        if made >= n:
            break
        (x0, y0), (x1, y1) = [(rng.uniform(A.x0 + 70, A.x1 - 70), rng.uniform(A.y0 + 70, A.y1 - 70)) for _ in range(2)]
        L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        if L < min(350, 0.6 * max(A.w, A.d)) or not all(clear(x0 + (x1 - x0) * t / max(L / 50, 1), y0 + (y1 - y0) * t / max(L / 50, 1))
                                                        for t in range(int(L / 50) + 1)):
            continue
        D.walker("Walker", [(x0, y0), (x1, y1)], body=rng.choice(("manny", "quinn")), speed=rng.uniform(70, 110), pause=rng.uniform(2, 9))
        made += 1
    # a furnished room rarely leaves a clear diagonal: walk its long way, along the longest clear stretch of a lane
    long = A.w >= A.d
    pt = (lambda u, v: (u, v)) if long else (lambda u, v: (v, u))
    (u0, u1), (v0, v1) = ((A.x0, A.x1), (A.y0, A.y1)) if long else ((A.y0, A.y1), (A.x0, A.x1))
    lanes = []
    for v in range(int(v0 + 60), int(v1 - 59), 30):
        best, start, last = (0, 0, 0), None, None
        for u in [*range(int(u0 + 60), int(u1 - 59), 25), None]:
            if u is not None and clear(*pt(u, v)):
                start, last = (u if start is None else start), u
            elif start is not None:
                best, start = max(best, (last - start, start, last)), None
        if best[0] >= 250:
            lanes.append((v, best[1], best[2]))
    rng.shuffle(lanes)
    used = []
    for v, a, b in lanes:
        if made >= n:
            break
        if any(abs(v - w) < 90 for w in used):   # two passers-by never share a lane
            continue
        used.append(v)
        m = a + (b - a) * rng.uniform(0.15, 0.85)   # start partway along, either way (all from the lane's west end, they bunched there)
        loop = [pt(m, v), pt(b, v), pt(a, v)] if rng.random() < 0.5 else [pt(m, v), pt(a, v), pt(b, v)]
        D.walker("Walker", loop, body=rng.choice(("manny", "quinn")), speed=rng.uniform(70, 110), pause=rng.uniform(2, 9))
        made += 1
    return made
