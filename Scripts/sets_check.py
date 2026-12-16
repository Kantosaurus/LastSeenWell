"""Dry checks for the set dressers (no Unreal): python3 Scripts/sets_check.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chapter_kit import Chapter  # noqa: E402
from sets_common import story_points  # noqa: E402

# kind: (ground?, width, depth, height, opening side) at the reference sizes (cm)
A_CASES = {
    "hdb_living": (False, 450, 400, 260, "S"), "hdb_kitchen": (False, 260, 380, 260, "S"),
    "hdb_bathroom": (False, 170, 240, 240, "S"), "hdb_bedroom": (False, 320, 360, 260, "S"),
    "hdb_corridor": (False, 1600, 180, 260, "W"), "void_deck": (True, 2400, 1600, 320, "S"),
    "wake": (True, 800, 1200, 300, "S"), "getai": (True, 2000, 2400, 800, "S"),
    "bus_stop": (True, 2400, 800, 400, "S"), "street": (True, 3000, 1200, 400, "S"),
    "car_park": (True, 2400, 1560, 300, "W"), "hawker": (False, 2400, 1800, 550, "S"),
    "mrt_platform": (False, 14000, 1760, 420, "W"), "columbarium": (False, 1200, 600, 320, "W"),
    "phone_stall": (False, 600, 600, 300, "S"), "condo_living": (False, 600, 450, 290, "S"),
}


def dry(kind, ground, w, d, h, side):
    """A chapter with one area, an opening, a player by it, a use-thing in the middle; returns (ch, story)."""
    ch = Chapter("Ch01", "Sets check", pov="Julian")
    ch.ground("Area", 0, 0, w, d) if ground else ch.room("Area", 0, 0, w, d, h=h)
    if ground:
        ch.grounds["Area"]["h"] = h
    span, mid = (300 if ground else 90), (w if side in "NS" else d) / 2
    ch.opening("Area", side, mid - span / 2, mid + span / 2)
    inside = 150 if min(w, d) >= 400 else -100
    ch.player({"S": (mid, inside), "N": (mid, d - inside), "W": (inside, mid), "E": (w - inside, mid)}[side])
    ch.thing("Key", (w / 2, d / 2, 40), "Take the key", size=(20, 20, 20))
    ch.use("Key")
    ch.end()
    return ch, story_points(ch)


def check_a():
    from sets_a import DRESSERS
    bad = []
    for kind, case in A_CASES.items():
        ch, story = dry(kind, *case)
        got = DRESSERS[kind](ch, "Area", seed=0)
        errs = ch.check()
        n_look = sum(1 for t in ch.things.values() if "examine" in t)
        problems = list(errs)
        if got["props"] < 8:
            problems.append(f"only {got['props']} props")
        if got["examines"] < 2 or n_look < 2:
            problems.append(f"only {got['examines']} things to look at")
        for name, p in ch.props.items():                        # inside the area, never on the story
            (ax, ay, _), (bx, by, _) = p["lo"], p["hi"]
            if ax < 0 or ay < 0 or bx > case[1] or by > case[2]:
                problems.append(f"{name} outside the area")
            if any(ax < c and a < bx and ay < e and b < by for a, b, c, e in story):
                problems.append(f"{name} sits on the story")
        for name, wk in ch.walkers.items():
            if any(not (0 <= x <= case[1] and 0 <= y <= case[2]) for x, y in wk["points"]):
                problems.append(f"walker {name} leaves the area")
        print(f"{'ok ' if not problems else 'BAD'} {kind:13} props={got['props']:3} looks={got['examines']} "
              f"life={got['life']:2} skipped={got['skipped']:3} actors={len(ch.props)}")
        bad += [f"{kind}: {p}" for p in problems]
    for p in bad:
        print("  ", p)
    return not bad


def check_b():
    from sets_b import DRESSERS, SIZES
    bad = []
    for kind, (w, d, h) in SIZES.items():
        ch, story = dry(kind, False, w, d, h, "S")
        DRESSERS[kind](ch, "Area", seed=0)
        problems = list(ch.check())
        looks = sum(1 for t in ch.things.values() if "examine" in t)
        if len(ch.props) < 5:  # a prop is a whole modelled piece now (a sofa, a rack), no longer a box part
            problems.append(f"only {len(ch.props)} props")
        if looks < 2:
            problems.append(f"only {looks} things to look at")
        for name, pr in ch.props.items():
            (ax, ay, _), (bx, by, _) = pr["lo"], pr["hi"]
            if min(ax, bx) < -1 or min(ay, by) < -1 or max(ax, bx) > w + 1 or max(ay, by) > d + 1:
                problems.append(f"{name} outside the area")
            if any(min(ax, bx) < c and a < max(ax, bx) and min(ay, by) < e and b2 < max(ay, by) for a, b2, c, e in story):
                problems.append(f"{name} sits on the story")
        print(f"{'ok ' if not problems else 'BAD'} {kind:13} props={len(ch.props):3} looks={looks} life={len(ch.walkers) + len(ch.motions):2}")
        bad += [f"{kind}: {p}" for p in problems]
    for p in bad:
        print("  ", p)
    return not bad


if __name__ == "__main__":
    ok = check_b() and check_a()
    sys.exit(0 if ok else 1)
