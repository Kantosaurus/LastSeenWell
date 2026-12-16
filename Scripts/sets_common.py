"""Shared helpers for the set dressers (sets_a.py, sets_b.py). Pure Python: works in --check and in Unreal."""
import random

from chapter_kit import MATERIALS

# Finishes for the multi-part furniture (2026-12-09). New names only: an MI_<name> already on disk is never rebuilt.
MATERIALS.update({
    "cabinet": ((0.6, 0.57, 0.52), 0.5, 0, None),    # laminated carcasses and doors, warm off-white
    "worktop": ((0.07, 0.07, 0.075), 0.3, 0, None),  # dark quartz worktops
    "oak": ((0.5, 0.35, 0.2), 0.55, 0, None),        # light timber
    "linen": ((0.8, 0.78, 0.73), 0.9, 0, None),      # sheets, pillows, table cloths
    "cushion": ((0.34, 0.31, 0.28), 1.0, 0, None),   # warm grey upholstery
    "enamel": ((0.8, 0.8, 0.78), 0.25, 0, None),     # appliance white (flat: "white" is the plaster scan)
})


class Area:
    """A room or ground of a Chapter, with the walls and openings it has."""

    def __init__(self, ch, name):
        self.ch, self.name = ch, name
        r = ch.rooms.get(name) or ch.grounds.get(name)
        if r is None:
            raise ValueError(f"dress: no room or ground named {name!r}")
        self.x0, self.y0, self.x1, self.y1 = r["x0"], r["y0"], r["x1"], r["y1"]
        self.h = r.get("h", 400)
        self.is_room = name in ch.rooms
        self.openings = [o for o in ch.openings if o["room"] == name]

    @property
    def w(self):
        return self.x1 - self.x0

    @property
    def d(self):
        return self.y1 - self.y0

    def centre(self):
        return ((self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2)


def story_points(ch, skip=(), floor=False, below=0):
    """Everything the story put down: props, things, people, points, cameras, the player start, walkers. Props whose
    names start with one of `skip` are left out (a place's own signature things, which dressing may sit beside), and
    with floor, props hung 1 m up or more (a frame on the wall leaves the floor under it free for a bench); with below,
    props and things no higher than that (a cabinet on the wall over the stretcher)."""
    pts = []
    for n, p in ch.props.items():
        z = min(p["lo"][2], p["hi"][2])
        if n.startswith(tuple(skip)) or (floor and z >= 100) or z >= 400 or max(p["lo"][2], p["hi"][2]) <= below:   # a roof hides nothing
            continue
        (ax, ay, _), (bx, by, _) = p["lo"], p["hi"]
        pts.append((min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)))
    for t in ch.things.values():
        if len(t["at"]) > 2 and t["at"][2] + (t["size"][2] if t.get("size") else 20) <= below:
            continue
        x, y = t["at"][:2]
        sx, sy = t["size"][:2] if t.get("size") else (20, 20)
        pts.append((x - sx / 2, y - sy / 2, x + sx / 2, y + sy / 2))
    for coll in (ch.people, ch.points):
        for p in coll.values():
            x, y = p["at"][:2]
            pts.append((x - 30, y - 30, x + 30, y + 30))
    for c in ch.cameras.values():
        x, y = c["at"][:2]
        pts.append((x - 40, y - 40, x + 40, y + 40))
    for (lo, hi) in getattr(ch, "reserved", []):
        pts.append((min(lo[0], hi[0]), min(lo[1], hi[1]), max(lo[0], hi[0]), max(lo[1], hi[1])))
    if ch.player_at:
        x, y = ch.player_at["at"][:2]
        pts.append((x - 60, y - 60, x + 60, y + 60))
    for d in ch.doors.values():
        x, y = d["hinge"]
        pts.append((x - d["width"], y - d["width"], x + d["width"], y + d["width"]))
    return pts


def keep_clear(ch, area, lo, hi, margin=60.0):
    """True if a prop box (lo, hi) may go here: inside the area, clear of the story and of doorways."""
    x0, y0, x1, y1 = min(lo[0], hi[0]), min(lo[1], hi[1]), max(lo[0], hi[0]), max(lo[1], hi[1])
    if x0 < area.x0 or y0 < area.y0 or x1 > area.x1 or y1 > area.y1:
        return False
    z0, z1 = min(lo[2], hi[2]), max(lo[2], hi[2])
    m = margin if z0 < 100 else min(margin, 10.0)   # a frame on the wall needs no walking room round the people below it
    for (a, b, c, d) in story_points(ch, floor=z1 < 100, below=z0 if z0 >= 100 else 0):
        if not (area.x0 - 5 <= (a + c) / 2 <= area.x1 + 5 and area.y0 - 5 <= (b + d) / 2 <= area.y1 + 5):
            continue   # the next room's story, behind the wall
        if x0 < c + m and a - m < x1 and y0 < d + m and b - m < y1:
            return False
    for w in getattr(ch, "windows", ()):  # nothing against a window above its sill (a TV hung on the glass); a frame's width is fine
        r, s = ch.rooms.get(w["room"]), w["side"]
        if not r or z1 <= w["z0"] + 30:   # a desk screen or a recliner back just over the sill is fine
            continue
        u0, u1 = (x0, x1) if s in "NS" else (y0, y1)
        near = {"W": x0 < r["x0"] + 40, "E": x1 > r["x1"] - 40, "S": y0 < r["y0"] + 40, "N": y1 > r["y1"] - 40}[s]
        inside = r["x0"] - 5 <= (x0 + x1) / 2 <= r["x1"] + 5 and r["y0"] - 5 <= (y0 + y1) / 2 <= r["y1"] + 5
        if near and inside and u0 < w["b"] - 15 and w["a"] + 15 < u1:
            return False
    for o in area.openings:  # a 110 cm apron in front of every doorway
        s, a, b = o["side"], o["a"], o["b"]
        if s in "NS":
            wy = area.y1 if s == "N" else area.y0
            apron = (a - 20, wy - 110, b + 20, wy + 110)
        else:
            wx = area.x1 if s == "E" else area.x0
            apron = (wx - 110, a - 20, wx + 110, b + 20)
        if x0 < apron[2] and apron[0] < x1 and y0 < apron[3] and apron[1] < y1:
            return False
    for p in ch.props.values():  # props already placed by earlier dressing
        (ax, ay, az), (bx, by, _) = p["lo"], p["hi"]
        if min(az, _) >= max(lo[2], hi[2], 100) or (z0 >= 100 and max(az, _) <= z0):
            continue   # hung on the wall above it (a frame over a bench, a cabinet over a counter), or standing under it
        if x0 < max(ax, bx) and min(ax, bx) < x1 and y0 < max(ay, by) and min(ay, by) < y1:
            return False
    return True


# Fab models (docs/third-party-assets.md). chapter_kit fits a model into the box it replaces: shape "path@yaw".
HOSP = "/Game/Fab/Modular_3D_hospital_environment"
FAB_BED, FAB_IV, FAB_WHEELCHAIR, FAB_BENCH = f"{HOSP}/bed1", f"{HOSP}/IV_Bag_holder", f"{HOSP}/wheel_chair1", f"{HOSP}/bench"
# Bounds (cm, from the editor): bed1 142x321x118, chair 82x97x140, cabinet_3 65x54x79, bench 236x78x127. The furniture is
# modelled about 1.4x life size, so its boxes take it to about 0.7. bed1's foot is +Y, so facing() puts its head to the wall.
FAB_CHAIR, FAB_LOCKER = f"{HOSP}/chair", f"{HOSP}/cabinet_3"
KIT = "/Game/ModernKitchenClutterPack/Mesh/GameReady"  # small kitchen things: give each a square box, it fits the widest side
FAB_POT, FAB_PAN, FAB_BOWL, FAB_MUG = f"{KIT}/KitchenClutter_Pot_01", f"{KIT}/KitchenClutter_Pan", f"{KIT}/KitchenClutter_Bowl_Large", f"{KIT}/KitchenClutter_Mug"
FAB_TEAPOT, FAB_PLATE, FAB_GLASS, FAB_RACK = f"{KIT}/Teapot_Full", f"{KIT}/KitchenClutter_Plate_Dinner", f"{KIT}/KitchenClutter_Glass_01", f"{KIT}/UtensilsFixed_Rack"
SUB = "/Game/NY_Subway/Meshes/SM_RSG_Subway_"
FAB_WATER, FAB_HELP = SUB + "Vending_Machine_Water", SUB + "Help_Point_01"
FAB_SHELTER = "/Game/BusStop_Shelter_A/StaticMesh/BusStop_Shelter_A"
# yaw that turns a model's +Y (its front, for these packs) away from the given wall, into the room
WALL_YAW = {"S": 0, "N": 180, "W": -90, "E": 90}


def facing(path, side, off=0):
    return f"{path}@{WALL_YAW[side] + off}"


class Dresser:
    """Adds things to one area with unique names and the keep-clear rule; counts what it skipped."""

    def __init__(self, ch, area_name, kind, seed=0):
        self.ch, self.area, self.kind = ch, Area(ch, area_name), kind
        self.rng = random.Random(f"{area_name}:{kind}:{seed}")
        self.n, self.skipped = 0, 0

    def _name(self, base):
        self.n += 1
        return f"{self.area.name}_{base}{self.n}"

    def prop(self, base, lo, hi, mat="wood", shape="box", margin=60.0):
        if not keep_clear(self.ch, self.area, lo, hi, margin):
            self.skipped += 1
            return None
        name = self._name(base)
        self.ch.prop(name, lo, hi, mat, shape)
        return name

    def examine(self, base, at, line, size=(20, 20, 20), mat="paper", shape="box", verb="Look"):
        x, y, z = at
        lo, hi = (x - size[0] / 2, y - size[1] / 2, z), (x + size[0] / 2, y + size[1] / 2, z + size[2])
        if not keep_clear(self.ch, self.area, lo, hi, 50.0):
            self.skipped += 1
            return None
        name = self._name(base)
        self.ch.examine(name, at, line, verb=verb, size=size, mat=mat, shape=shape)
        return name

    def lamp(self, base, at, kelvin=3300, intensity=6.0, radius=600):
        name = self._name(base)
        self.ch.lamp(at, kelvin, intensity, radius, name=name)
        return name

    def motion(self, base, kind, at, **kw):
        name = self._name(base)
        self.ch.motion(name, kind, at, **kw)
        return name

    def walker(self, base, points, **kw):
        name = self._name(base)
        self.ch.walker(name, points, **kw)
        return name
