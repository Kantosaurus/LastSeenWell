"""Shared helpers for the set dressers (sets_a.py, sets_b.py). Pure Python: works in --check and in Unreal."""
import random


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


def story_points(ch):
    """Everything the story put down: props, things, people, points, cameras, the player start, walkers."""
    pts = []
    for p in ch.props.values():
        (ax, ay, _), (bx, by, _) = p["lo"], p["hi"]
        pts.append((min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)))
    for t in ch.things.values():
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
    for (a, b, c, d) in story_points(ch):
        if x0 < c + margin and a - margin < x1 and y0 < d + margin and b - margin < y1:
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
        (ax, ay, _), (bx, by, _) = p["lo"], p["hi"]
        if x0 < max(ax, bx) and min(ax, bx) < x1 and y0 < max(ay, by) and min(ay, by) < y1:
            return False
    return True


# Fab models (docs/third-party-assets.md). chapter_kit fits a model into the box it replaces: shape "path@yaw".
HOSP = "/Game/Fab/Modular_3D_hospital_environment"
FAB_BED, FAB_IV, FAB_WHEELCHAIR, FAB_BENCH = f"{HOSP}/bed1", f"{HOSP}/IV_Bag_holder", f"{HOSP}/wheel_chair1", f"{HOSP}/bench"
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
