"""Dress the four hand-built maps (Prologue, NightDesk, Floor0814, Kitchen0740) with the real-world set pieces.

Each map's existing furniture, story objects and walking lines are reserved, so the dressing only fills what is
left. The bathroom of the stroke is not dressed: its shots are composed. Re-runnable (replaces the Dressing folder).
    Scripts/ue.sh py Scripts/dress_handbuilt.py        (python3 Scripts/dress_handbuilt.py checks it without Unreal)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chapter_kit import Chapter, unreal  # noqa: E402
from sets import dress  # noqa: E402


def corridor(ch, points, width=120):
    """Reserve a walking lane through these floor points (boxes every 50 cm along each leg)."""
    import math
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 50))
        for i in range(n + 1):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            ch.reserve((x - width / 2, y - width / 2, 0), (x + width / 2, y + width / 2, 200))


def load(path):
    if unreal:
        return unreal.EditorLoadingAndSavingUtils.load_map(path)
    return None


def save(world, path):
    if unreal:
        unreal.EditorLoadingAndSavingUtils.save_map(world, path)


# ---------------- Prologue: the bus stop and the flat ----------------
world = load("/Game/Maps/Prologue")
ch = Chapter("Prologue", "Prologue · 21:52", pov="Mum")
ch.player((-2440, -1990), yaw=0)
ch.ground("Pavement", -3200, -2040, -800, -1690)
ch.sky("night", haze=25.0)                                     # the estate beyond; this map's exposure is darker
ch.ground("Road", -3200, -2800, -800, -2050)                   # two lanes: the built map has only the kerb lane
for lo, hi in [((-2570, -1910, 0), (-2290, -1735, 240)),      # the shelter
               ((-2160, -1800, 0), (-2040, -1690, 200)),      # the man, his bag
               ((-2920, -2040, 0), (-2880, -2010, 520)), ((-2070, -2040, 0), (-2030, -2010, 520)),
               ((-1270, -2040, 0), (-1230, -2010, 520)),      # lamp posts
               ((-2700, -2400, 0), (-1600, -2150, 300))]:     # the bus she got off
    ch.reserve(lo, hi)
corridor(ch, [(-2440, -1990), (-2300, -1900), (-2150, -1830), (-1150, -1880)])  # off the bus, past him, home
dress(ch, "Pavement", "bus_stop", road="S")                  # the road is south of the pavement
dress(ch, "Road", "street", road="N")                          # kerb lane by the pavement, the far lane south
ch.prop("RoadFar", (-3200, -2800, -22), (-800, -2450, -12), "asphalt")  # after the dressing: its footprint would refuse it
ch.room("Flat", 0, 210, 600, 610)
ch.opening("Flat", "S", 150, 225)      # the bathroom door
ch.opening("Flat", "E", 255, 345)      # the front door
for lo, hi in [((176, 546, 0), (560, 610, 120)),                # counter, kettle, mug
               ((0, 380, 0), (100, 560, 85)), ((130, 420, 0), (180, 470, 10)),  # sofa, cat bed
               ((440, 440, 0), (500, 530, 10)),                 # the bowl and where the cat waits
               ((150, 210, 0), (230, 300, 210)), ((215, 210, 0), (230, 290, 210))]:  # the open bathroom door
    ch.reserve(lo, hi)
corridor(ch, [(540, 300), (420, 420), (300, 540), (470, 500), (360, 540), (300, 320), (187, 270), (187, 215)])
ch.examine("MumLanyard", (585, 380, 140), "Her hospital lanyard on its hook. The photo is ten years old.",
           size=(4, 8, 12), mat="blue")
ch.examine("RheaRota", (120, 607, 140), "Rhea's rota, stuck to the fridge door. Nights, all week.",
           size=(22, 2, 30), mat="paper")
dress(ch, "Flat", "hdb_living")
# the shelter she got off at: the Fab model in place of build_evening's four boxes (removed here, so this re-runs)
from sets_common import facing, FAB_SHELTER  # noqa: E402
from sets_a import SHELTER_TURN  # noqa: E402
ch.prop("ShelterFab", (-2570, -1910, 0), (-2290, -1735, 285), "metal", facing(FAB_SHELTER, "N", SHELTER_TURN))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if a.get_actor_label().startswith("Shelter_"):
        sub.destroy_actor(a)
ch.build_extras()
save(world, "/Game/Maps/Prologue")

# ---------------- NightDesk: the Floor at night, the pantry ----------------
world = load("/Game/Maps/NightDesk")
ch = Chapter("NightDesk", "Chapter 9 · The Night Desk", pov="Julian")
ch.player((120, 160), yaw=30)
ch.room("Floor", 0, 0, 1200, 800, h=300)
for lo, hi in [((330, 630, 0), (1010, 800, 160)),               # booths 12-14
               ((1150, 430, 0), (1200, 580, 220))]:              # key room door and reader
    ch.reserve(lo, hi)
corridor(ch, [(120, 160), (890, 660)])                           # his walk to booth 14
dress(ch, "Floor", "office_floor")
ch.room("Pantry", 1400, 0, 1800, 400, h=260)
ch.opening("Pantry", "S", 1500, 1600)
for lo, hi in [((1516, 336, 0), (1800, 400, 110)), ((1500, 0, 0), (1660, 330, 200)), ((1720, 50, 0), (1800, 130, 200))]:
    ch.reserve(lo, hi)
dress(ch, "Pantry", "pantry")
ch.build_extras()
save(world, "/Game/Maps/NightDesk")

# ---------------- Floor0814: Vance at 08:14 ----------------
world = load("/Game/Maps/Floor0814")
ch = Chapter("Floor0814", "Chapter 10 · The Row", pov="Vance")
ch.player((120, 120), yaw=40)
ch.room("Office", 0, 0, 900, 700, h=300)
for lo, hi in [((500, 500, 0), (800, 660, 170)), ((600, 380, 0), (700, 460, 200))]:
    ch.reserve(lo, hi)
corridor(ch, [(120, 120), (650, 500)])
dress(ch, "Office", "office_floor")
ch.build_extras()
save(world, "/Game/Maps/Floor0814")

# ---------------- Kitchen0740: Rhea's kitchen ----------------
world = load("/Game/Maps/Kitchen0740")
ch = Chapter("Kitchen0740", "Chapter 11 · 07:40", pov="Rhea")
ch.player((480, 80), yaw=120)
ch.room("Kitchen", 0, 0, 600, 450, h=250)
for lo, hi in [((96, 376, 0), (560, 450, 120)), ((180, 120, 0), (380, 260, 80)), ((130, 370, 0), (210, 450, 180)),
               ]:                                                # counter and mugs, table, Maya
    ch.reserve(lo, hi)
corridor(ch, [(480, 80), (348, 330), (290, 330)])                 # her walk to the mugs
ch.examine("MumsMug", (420, 420, 92), "Mum's old mug. Nobody uses it. Nobody moves it.", size=(9, 9, 11), mat="white", shape="cylinder")
dress(ch, "Kitchen", "hdb_kitchen")
ch.build_extras()
save(world, "/Game/Maps/Kitchen0740")
print("HANDBUILT dressed")
