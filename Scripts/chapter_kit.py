"""Chapter kit: one chapter of Last Seen Well as data -> a greybox map with an AStoryChapter director.

A chapter file (Scripts/chapters/chNN.py) looks like:

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from chapter_kit import *

    ch = Chapter("Ch01", "Chapter 1 · Introduction", pov="Julian")
    ch.room("Flat", 0, 0, 600, 450, light="warm")              # walls, floor, ceiling, a light
    ch.opening("Flat", "E", 150, 240)                           # a doorway in a wall
    ch.window("Flat", "N", 200, 400, time="day")
    ch.prop("Table", (200, 150, 0), (360, 260, 74), "wood")
    ch.person("Leo", (300, 120), yaw=90)                        # idle; every person is a MetaHuman (cast_of: CAST, Maya, EXTRAS)
    ch.thing("Letter", (260, 200, 76), "Read the letter", size=(20, 28, 1), mat="paper")
    ch.point("Door", (560, 200), yaw=180)                       # a teleport target
    ch.camera("Close", (420, 80, 160), look_at=(300, 120, 150))
    ch.player((520, 80), yaw=180)                               # the POV character, as their MetaHuman

    ch.card("Day 1 · 06:40")
    ch.use("Letter", effects=[fact("scene.Ch01.ReadLetter")])
    ch.lines([line("LEO", "What does it say?"), line("JULIAN", "It says flagged.")], camera="Close", show=["Leo"])
    ch.choice("", [opt("Tell him", effects=[metric("PTL", 2)], reply="It's a review."),
                   opt("Say nothing", goto="quiet")], timer=8, silence=1)
    ch.phone("Leo", [line("Leo", "Where are you?"), line("me", "Coming home.")], typed=True)
    ch.label("quiet"); ch.effect([fact("flag.Something", "Yes")])
    ch.end(next="Ch02")
    ch.build()

Check without Unreal:  python3 Scripts/chapter_kit.py --check Scripts/chapters/ch01.py
Build in Unreal:       Scripts/ue.sh py Scripts/chapters/ch01.py

Rules the checker enforces: unique names; every referenced name exists; goto labels exist; metrics are
PTL, FMS, CD, RS_Julian, RS_Maya; band conditions use real band names; exactly one player; the chapter
ends with end(); end(next=...) names a map in RUNNING_ORDER; coordinates are in cm with Z up; rooms do
not overlap; things are within 1 m of the floor of some room or ground; timed choices give a silence
option. Gameplay values never appear as numbers on screen (anti-pillar): metrics move silently.
"""
import math
import os
import re
import sys
import zlib

try:
    import unreal
except ImportError:
    unreal = None

RUNNING_ORDER = ["Title", "Prologue", "Ch01", "Ch02", "Ch03", "Ch04", "Ch05", "Ch06", "Ch07", "Ch08",
                 "NightDesk", "Ch09b", "Floor0814", "Ch10b", "Kitchen0740", "Ch11", "Ch12", "Ch13", "Ch14",
                 "Ch15", "Ch16", "Ch17", "Ch18", "Ch19", "Ch20", "Ch21", "Ch22"]
METRICS = {"PTL", "FMS", "CD", "RS_Julian", "RS_Maya"}
BANDS = {"PTL": ["Quiet", "Noticed", "Wanted"], "FMS": ["Frayed", "Strained", "Steady"],
         "CD": ["Loyal", "Wavering", "Defiant"], "RS_Julian": ["Nominal", "Anomalous", "Flagged", "Broken"],
         "RS_Maya": ["Nominal", "Anomalous", "Flagged", "Broken"]}
# name: (colour rgb, roughness, metallic, emissive rgb)
MATERIALS = {
    "paint": ((0.55, 0.52, 0.45), 0.9, 0, None), "white": ((0.75, 0.75, 0.73), 0.8, 0, None),
    "concrete": ((0.32, 0.32, 0.31), 0.95, 0, None), "brick": ((0.14, 0.09, 0.08), 0.9, 0, None),
    "wood": ((0.35, 0.25, 0.16), 0.5, 0, None), "dark": ((0.05, 0.05, 0.06), 0.6, 0, None),
    "metal": ((0.55, 0.56, 0.58), 0.3, 1, None), "fabric": ((0.2, 0.24, 0.3), 1.0, 0, None),
    "red": ((0.4, 0.06, 0.05), 0.7, 0, None), "green": ((0.08, 0.2, 0.12), 0.6, 0, None),
    "blue": ((0.08, 0.12, 0.28), 0.6, 0, None), "paper": ((0.85, 0.84, 0.8), 0.95, 0, None),
    "glass": ((0.03, 0.035, 0.04), 0.1, 0.5, None), "asphalt": ((0.07, 0.07, 0.075), 0.55, 0, None),
    "tile": ((0.42, 0.52, 0.47), 0.3, 0, None), "carpet": ((0.1, 0.11, 0.12), 0.95, 0, None),
    "floor": ((0.3, 0.22, 0.15), 0.6, 0, None), "skin": ((0.55, 0.4, 0.32), 0.6, 0, None),
    "screen": ((0, 0, 0), 0.2, 0, (0.25, 0.32, 0.3)), "lamp": ((0, 0, 0), 0.5, 0, (8, 6, 3)),
    "day": ((0, 0, 0), 0.5, 0, (2.2, 2.4, 2.6)), "night": ((0, 0, 0), 0.3, 0, (0.01, 0.018, 0.04)),
    "sodium": ((0, 0, 0), 0.5, 0, (12, 6, 1.5)), "alarm": ((0, 0, 0), 0.5, 0, (6, 0.2, 0.15)),
    # set dressers (sets_a.py)
    "orange": ((0.62, 0.24, 0.03), 0.6, 0, None), "marble": ((0.78, 0.77, 0.74), 0.25, 0, None),
    "gold": ((0.62, 0.45, 0.14), 0.3, 1, None), "yellow": ((0.62, 0.5, 0.05), 0.6, 0, None),
    "ledpink": ((0, 0, 0), 0.5, 0, (6, 0.4, 3)), "ledblue": ((0, 0, 0), 0.5, 0, (0.4, 1.2, 7)),
    "steel": ((0.62, 0.63, 0.64), 0.4, 0.35, None),   # satin stainless: "metal" reads black at night with little to reflect
}
# Scanned surfaces (Fab Megascans, world-aligned by M_SurfaceTex; Scripts/make_textured_surfaces.py builds the master).
# name: (scan, tint rgb, cm per repeat, roughness scale, scan colour 0-1, relief 0-1). Jacinto's HDB floors are terrazzo;
# wet rooms ceramic; walls are flat cream paint over the plaster scan's grain (its own colour is peeling and stained).
_SCAN = "/Game/Fab/Megascans/Surfaces"
TEXTURED = {
    "floor": (f"{_SCAN}/Terrazzo_Tiles_tjqledaew/Medium/tjqledaew_tier_2/Textures/T_tjqledaew_2K", (0.95, 0.92, 0.88), 160, 1.0, 1.0, 1.0),
    "tile": (f"{_SCAN}/Dirty_Ceramic_Tiles_ukmmdegn/Medium/ukmmdegn_tier_2/Textures/T_ukmmdegn_2K", (1.0, 1.0, 1.0), 120, 1.0, 1.0, 1.0),
    "concrete": (f"{_SCAN}/Dusty_Concrete_Floor_wckscdz/Medium/wckscdz_tier_2/Textures/T_wckscdz_2K", (1.0, 1.0, 1.0), 300, 1.0, 1.0, 1.0),
    "paint": (f"{_SCAN}/Worn_Painted_Plaster_Wall_tlomdhrqx/Medium/tlomdhrqx_tier_2/Textures/T_tlomdhrqx_2K", (0.64, 0.62, 0.56), 250, 1.0, 0.08, 0.3),
    # white walls and ceilings are painted plaster too (2026-12-09 polish): flat white read as greybox
    "white": (f"{_SCAN}/Worn_Painted_Plaster_Wall_tlomdhrqx/Medium/tlomdhrqx_tier_2/Textures/T_tlomdhrqx_2K", (0.76, 0.75, 0.72), 250, 1.0, 0.05, 0.25),
}
from places import PLACES, SURFACES, FLATS, look_at  # noqa: E402  each real place's own walls, floor, light, furniture
TEXTURED.update(SURFACES)


def split_shape(shape):
    """A model's shape "path[@yaw][!][#tint]", the marks in any order after the path (sets_b's facing() puts @yaw last):
    its path, yaw, whether it stretches to fill its box (!) and its tint, "" for none."""
    path, rest = re.match(r"([^@!#]*)(.*)", shape).groups()
    yaw, tint = re.search(r"@(-?[\d.]+)", rest), re.search(r"#([^@!]*)", rest)
    return path, float(yaw.group(1)) if yaw else 0.0, "!" in rest, tint.group(1) if tint else ""


def retint(shape, mats):
    """shape with its tint's materials put through a place's palette (mats: wood -> oak ...)."""
    def one(t):
        k, eq, v = t.rpartition("=")
        return f"{k}{eq}{mats.get(v, v)}"
    return re.sub(r"#([^@!]*)", lambda m: "#" + ",".join(one(t) for t in m.group(1).split(",")), shape) if mats else shape


assert split_shape("/G/m/@90!#Body=wood,Top=steel") == ("/G/m/", 90.0, True, "Body=wood,Top=steel")
assert split_shape("/G/m!#red@270") == ("/G/m", 270.0, True, "red") and split_shape("/G/m") == ("/G/m", 0.0, False, "")
assert retint("/G/m@90!#Body=wood,Top=steel", {"wood": "oak"}) == "/G/m@90!#Body=oak,Top=steel"
assert retint("/G/m@90#wood", {"wood": "oak"}) == "/G/m@90#oak"
CEILING_SHARE, SIDE_SHARE, ROOM_REF = 0.7, 0.45, 700  # ROOM_REF: cm across, the room size LIGHTS are set for  # a room's ceiling light and its lamp-height side light, as shares of LIGHTS

MATERIALS.update({  # sets_b.py (work and care places)
    "laminate": ((0.6, 0.6, 0.58), 0.45, 0, None), "teal": ((0.05, 0.22, 0.24), 0.7, 0, None),
    "orange": ((0.6, 0.18, 0.02), 0.6, 0, None), "yellow": ((0.62, 0.48, 0.05), 0.6, 0, None),
    "cardboard": ((0.42, 0.3, 0.18), 0.9, 0, None), "led": ((0, 0, 0), 0.5, 0, (0.3, 2.5, 0.6)), "backcloth": ((0, 0, 0), 0.5, 0, (1.6, 0.18, 0.45)),
})
MATERIALS.update({  # the night skyline: HDB common-corridor tubes and lit homes, seen from 50-80 m
    "corridor": ((0, 0, 0), 0.5, 0, (1.4, 1.6, 1.7)), "homelit": ((0, 0, 0), 0.5, 0, (1.6, 1.1, 0.55)),
})
MATERIALS.update(FLATS)
MATERIALS["blind"] = ((0.62, 0.58, 0.5), 0.9, 0, None)   # a linen roller blind
NIGHT_HAZE = (0.02, 0.014, 0.011)  # a Singapore night sky is never black: sodium and LED glow off low cloud
DAY_HAZE = (0.7, 0.85, 1.05)       # and by day a pale, humid blue-white, never a clear deep blue
LIGHTS = {"warm": (3300, 9), "cold": (5200, 8), "dim": (3300, 3.5), "day": (6000, 12), "none": None}
AMBIENCES = {"room", "kitchen", "office", "street", "bath", "none"}


def fact(key, value="Yes"):
    return {"key": key, "value": value}


def metric(name, delta):
    if name not in METRICS:
        raise ValueError(f"metric {name!r}: use one of {sorted(METRICS)}")
    return {"metric": name, "delta": float(delta)}


def when(key, value="Yes"):
    return {"key": key, "value": value, "negate": False}


def unless(key, value="Yes"):
    return {"key": key, "value": value, "negate": True}


def band(metric_name, name, negate=False):
    if name not in BANDS.get(metric_name, []):
        raise ValueError(f"band {metric_name}={name!r}: use one of {BANDS.get(metric_name)}")
    return {"key": f"band.{metric_name}", "value": name, "negate": negate}


def line(speaker, text, pause=0.6, requires=(), show=(), hide=()):
    return {"speaker": speaker, "text": text, "pause": pause, "requires": list(requires), "show": list(show), "hide": list(hide)}


def opt(label, effects=(), goto=None, hold=False, reply="", requires=()):
    return {"label": label, "effects": list(effects), "goto": goto, "hold": hold, "reply": reply, "requires": list(requires)}


# The score (design/gdd/audio.md Rule 3, revised 2026-11-09): one quiet piano piece per voice, /Game/Audio/mus_*.
# A chapter can name another (Ch22 closes on the title's piece) or "" for none.
CAST = ("Rhea", "Julian", "Leo", "Vance", "Kessler", "Claire",  # the poster's MetaHumans: /Game/MetaHumans/<Name>/BP_<Name>
        "Agnes", "Priya", "Faizal", "Wren")                        # the named side roles, each their own face
# Everyone else is played by a shared face (Kelvin, Walter, Jorge; Lani, Sunita, Vivian), chosen per map so that
# no two people in one scene look alike. Keyed by (map, person or walker name).
EXTRAS = {
    ("Ch02", "Receptionist"): "Lani", ("Ch02", "MrsTan"): "Sunita", ("Ch02", "Neighbour2"): "Walter",
    ("Ch03", "IreneCarried"): "Vivian", ("Ch03", "IreneDown"): "Vivian",   # Irene Doyle, under the blanket
    ("Ch04", "Colleague"): "Sunita",
    ("Ch05", "Clerk"): "Lani", ("Ch05", "Guard"): "Kelvin", ("Ch05", "GuardUp"): "Kelvin",
    ("Ch06", "Porter"): "Kelvin", ("Ch06", "Mourner"): "Walter",
    ("Ch07", "Technician"): "Kelvin", ("Ch07", "Licensee"): "Sunita", ("Ch07", "RunawayEcho"): "Jorge",
    ("Ch07", "Shopper"): "Lani", ("Ch07", "Uncle"): "Walter",
    ("Ch08", "Clerk"): "Walter",
    ("Ch11", "Manager"): "Walter", ("Ch11", "Colleague"): "Sunita",
    ("Ch15", "Reviewer"): "Lani",
    ("Ch17", "Manager"): "Jorge",
    ("Ch18", "Nurse"): "Vivian", ("Ch18", "Guard"): "Jorge", ("Ch18", "Staff"): "Walter", ("Ch18", "Commuter"): "Lani",
    ("Ch20", "Singer"): "Lani", ("Ch20", "Auntie"): "Sunita", ("Ch20", "Friend"): "Vivian",
    ("Ch21", "Officer"): "Kelvin",
    ("Ch22", "Visitor"): "Vivian",
}
# Passers-by the set dressing adds (sets_a/sets_b `_walk`, body "manny" or "quinn") take these faces in turn.
PASSERS = {"manny": ("Jorge", "Kelvin", "Walter"), "quinn": ("Vivian", "Lani", "Sunita")}


def cast_of(name, where=""):
    """The MetaHuman that plays a person, walker or POV in map `where`: their own ("LeoKitchen" -> "Leo"),
    Maya's for her and her Echo ("MayaCab" -> "Mum"), or the shared face EXTRAS gives the role there."""
    if name.startswith("Maya"):
        return "Mum"
    who = next((c for c in CAST if name.startswith(c)), None) or EXTRAS.get((where, name))
    if who is None:
        raise ValueError(f"{name} in {where} has no MetaHuman: add it to chapter_kit.EXTRAS")
    return who


def cast_class(who):
    return unreal.EditorAssetLibrary.load_blueprint_class(f"/Game/MetaHumans/{who}/BP_{who}")


def spawn_cast(actors, who, label, loc, rot, anim, asleep=False):
    """A cast MetaHuman standing in the level, looping `anim` on its body (offset by label so a crowd isn't in step).
    Nothing on it collides. asleep: only the head shows (the rest is under a blanket) and ULSWBodyAnim keeps the eyes shut."""
    a = actors.spawn_actor_from_class(cast_class(who), loc, rot)
    # first: setting an actor property re-runs the construction script, which replaces the components below
    a.modify()
    a.set_editor_property("tags", [label] + (["Asleep"] if asleep else []))  # AStoryChapter finds a line's speaker by this
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        c.modify()
        c.set_collision_profile_name("NoCollision")
    body = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Body")
    body.override_animation_data(anim, True, True, (sum(map(ord, label)) % 20) / 10.0, 1.0)
    if asleep:
        # the face copies the body's pose and curves (closed eyes): the hidden body must still animate
        body.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_name() != "Face":   # the body and its outfit meshes; the grooms ride on the face
                c.set_visibility(False)
    return a


# pose="lie" (probed on BP_Vivian, Saved/probe_lie.txt): tilted LIE_TILT from the heels her head bone is 15 cm above the
# root and 162 cm along, the back of her skull 8 cm behind it, so a root LIE_BACK above the bed rests her head on the
# 11 cm pillow (sinking 1 cm) and her collarbones at the blanket's edge (tools/blender/patient.py). Her body is hidden.
LIE_BACK, LIE_TILT = 3.0, 5.0


def lying(yaw, feet):
    """pose="lie": on her back, head toward yaw, raised LIE_TILT on the pillow; feet: the point on the bed under her heels."""
    t, y = math.radians(LIE_TILT), math.radians(yaw)
    rot = unreal.MathLibrary.make_rot_from_zy(unreal.Vector(math.cos(t) * math.cos(y), math.cos(t) * math.sin(y), math.sin(t)),
                                               unreal.Vector(0, 0, 1))   # standing up becomes the head's way; facing, up
    return rot, unreal.Vector(feet[0], feet[1], feet[2] + LIE_BACK)


MUSIC = {"Julian": "mus_julian", "Vance": "mus_vance", "Rhea": "mus_rhea"}
MUSIC_PIECES = set(MUSIC.values()) | {"mus_title", ""}

# what her hand touches, heard: (words in the thing's name or verb, sound); first match wins, "" is silence
TOUCH = [(("listen", "keep going", " run ", "go in", "go down", "leave", "stand at", "keep still"), ""),
         (("look at",), None), (("click",), "sfx_switch"),
         (("pour", "wash"), "sfx_pour"), (("make a coffee",), "sfx_kettle"),
         (("door",), "sfx_door"), (("bell",), "sfx_bell"), (("reader", "swipe"), "sfx_card"),
         (("sit", "empty chair", "stand up"), "sfx_sit"),
         (("lanyard", "badge", "key ", "keyserver", "aegiscard"), "sfx_keys"),
         (("mug", "drink"), "sfx_mug")]
CLOTH = ("bag", "glove", "damper", "patient", "irene", "chest", "rail", "curtain", "kneel")


def touch_sound(name, t):
    """A thing's sound when the chapter names none: by what it is (TOUCH), a screen (tapped or typed at), paper, cloth.
    None: the soft touch; "": nothing."""
    if t.get("sound"):
        return t["sound"]
    if t.get("toggle"):
        return "sfx_switch"
    verb = t["verb"].lower()
    if verb.startswith("play"):
        return "sfx_piano" if "keys" in name.lower() else None   # the twelve bars, stopping on the chord
    if verb == "look":
        return None                                          # an aside about something on a wall
    words = f" {name} {verb} ".lower()
    for keys, snd in TOUCH:
        if any(k in words for k in keys):
            return snd
    if t.get("mat") == "screen":
        return "sfx_tick" if max(t.get("size", (99,))) <= 16 else "sfx_keyboard"   # a phone is tapped, a desk typed at
    if verb.startswith(("read", "tear", "sign", "hold out", "show", "hand", "write")):
        return "sfx_paper"
    if any(k in words for k in CLOTH):
        return "sfx_cloth"
    return "sfx_paper" if t.get("mat") == "paper" else None


class Chapter:
    def __init__(self, map_name, title, pov, ambience=None, music=None):
        if ambience is not None and ambience not in AMBIENCES:
            raise ValueError(f"ambience {ambience!r}: use one of {sorted(AMBIENCES)}")
        self.ambience = ambience
        self.music = MUSIC.get(pov, "") if music is None else music
        if self.music not in MUSIC_PIECES:
            raise ValueError(f"music {music!r}: use one of {sorted(MUSIC_PIECES)}")
        if map_name not in RUNNING_ORDER:
            raise ValueError(f"{map_name} is not in RUNNING_ORDER")
        self.map, self.title, self.pov = map_name, title, pov
        self.rooms, self.openings, self.windows, self.props, self.people = {}, [], [], {}, {}
        self.things, self.points, self.cameras, self.grounds, self.lights = {}, {}, {}, {}, []
        self.sky_mode, self.player_at, self.beats, self._label = None, None, [], None
        self.walkers, self.motions, self.doors, self.switches = {}, {}, {}, {}
        self.reserved = []  # boxes the dressing keeps clear of but the kit never builds (hand-built maps)
        self.beds = []  # (name, x0, y0, x1, y1, asset): a sound you stand inside, over the room tone

    # ---------------- sets ----------------
    def room(self, name, x0, y0, x1, y1, h=260, floor="floor", walls="paint", light="warm", ceiling=True, place=None):
        """place: a key of places.PLACES, the real place this room is (its walls, floor, light and furniture)."""
        self._new(name)
        self.rooms[name] = dict(x0=x0, y0=y0, x1=x1, y1=y1, h=h, floor=floor, walls=walls, light=light, ceiling=ceiling, place=place)

    def ground(self, name, x0, y0, x1, y1, mat="concrete", place=None):
        self._new(name)
        self.grounds[name] = dict(x0=x0, y0=y0, x1=x1, y1=y1, mat=mat, place=place)

    def sky(self, mode="night", haze=1.0, city=True, sun=None):
        """haze scales the night sky's glow for a map with its own exposure (the Prologue is darker). city: the living
        city around the set (streetlife.city); off where a map builds its own street (the Prologue)."""
        self.sky_mode, self.haze, self.city_on, self.sun_at = mode, haze, city, sun   # sun: (kelvin, lux, pitch) in place of the mode's

    def opening(self, room, side, a, b, top=210):
        self.openings.append(dict(room=room, side=side, a=a, b=b, top=top))

    def window(self, room, side, a, b, time="day", z0=90, z1=210, name=None, open=False):
        """name: a day window's daylight, for a beat to hide (night falls, a blind comes down)."""
        if name:
            self._new(name)
        self.windows.append(dict(room=room, side=side, a=a, b=b, time=time, z0=z0, z1=z1, name=name, open=open))

    def prop(self, name, lo, hi, mat="wood", shape="box", hidden=False):
        """hidden: out of sight until a beat shows it (a blind drawn for the night)."""
        self._new(name)
        self.props[name] = dict(lo=lo, hi=hi, mat=mat, shape=shape, hidden=hidden)

    def sound(self, name, lo, hi, asset):
        """A sound bed filling lo..hi (x, y): rain on the car roof, the getai's crowd. A room or ground whose place has
        a `sound` (places.PLACES) gets one by itself. Skipped at build time while /Game/Audio/<asset> is missing."""
        self._new(name)
        self.beds.append((name, lo[0], lo[1], hi[0], hi[1], asset))

    def lamp(self, at, kelvin=3000, intensity=8.0, radius=600, name=None, specular=1.0):
        """specular=0: light with no highlight of its own (a glow standing in for a screen, which a point light
        drew as a hot spot on the glass in front of it)."""
        if name:
            self._new(name)
        self.lights.append(dict(at=at, kelvin=kelvin, intensity=intensity, radius=radius, name=name, specular=specular))

    # ---------------- life and interaction ----------------
    def walker(self, name, points, body="manny", speed=95.0, pause=3.0):
        """Someone going about their day along a loop of floor points (x, y)."""
        self._new(name)
        if len(points) < 2:
            raise ValueError(f"walker {name}: give at least two points")
        self.walkers[name] = dict(points=points, body=body, speed=speed, pause=pause)

    def motion(self, name, kind, at, yaw=0, offset=(3000, 0, 0), period=8.0, gap=12.0, dwell=0.0, rate=None,
               size=None, mat=None, light=None, phase=0.0, sound=None):
        """kind: fan | bus | car | train | bird | flicker | sway | streetlamp (see AAmbientMotion). A streetlamp is a
        sodium lamp head and its light going by: outside a moving vehicle's windows, the street passing.
        sound: the asset it makes (Builder.PRACTICAL has each kind's own; "" for silence), heard from it."""
        self._new(name)
        if kind not in ("fan", "bus", "car", "train", "bird", "flicker", "sway", "streetlamp"):
            raise ValueError(f"motion {name}: kind {kind!r}")
        if kind == "flicker" and not light:
            raise ValueError(f"motion {name}: flicker needs light=<a named lamp>")
        self.motions[name] = dict(kind=kind, at=at, yaw=yaw, offset=offset, period=period, gap=gap, dwell=dwell,
                                  rate=rate, size=size, mat=mat, light=light, phase=phase, sound=sound)

    def examine(self, name, at, line, verb="Look", size=(20, 20, 20), mat="paper", shape="box", prompt_z=20):
        """Something she can look at, any time: a short aside (<= 90 characters, her eye, not a narrator)."""
        if len(line) > 90:
            raise ValueError(f"examine {name}: keep the line under 90 characters")
        self.thing(name, at, verb, size=size, mat=mat, shape=shape, prompt_z=prompt_z)
        self.things[name].update(examine=line, repeatable=True)

    def door(self, name, hinge, width=90, height=205, yaw=0, swing=90, open=False, mat="wood", verb="Open the door",
             enabled=True):
        """A door hinged at (x, y); closed it runs along yaw from the hinge. open=True starts it open. A Use beat may name
        it (going into a room). enabled=False: shut for good, no prompt (the door she came in by, the set ending behind it)."""
        self._new(name)
        self.doors[name] = dict(hinge=hinge, width=width, height=height, yaw=yaw, swing=swing, open=open, mat=mat, verb=verb,
                                enabled=enabled)

    def switch(self, name, at, lamps, verb="Switch the light"):
        """A light switch toggling named lamps (or a TV)."""
        self.thing(name, at, verb, size=(3, 8, 12), mat="white", prompt_z=10)
        self.things[name].update(toggle=list(lamps), repeatable=True)

    def tv(self, name, at, yaw=0, size=(110, 6, 65), on=True):
        """A TV: a screen that glows and flickers, and a remote to switch it."""
        x, y, z = at
        self.prop(f"{name}_Body", (x - size[0] / 2, y - size[1] / 2, z), (x + size[0] / 2, y + size[1] / 2, z + size[2]), "dark")
        self.lamp((x, y, z + size[2] / 2), kelvin=7500, intensity=2.5 if on else 0.0, radius=350, name=f"{name}_Glow")
        self.motion(f"{name}_Flicker", "flicker", (x, y, z + size[2] + 5), light=f"{name}_Glow", rate=40)


    def person(self, name, at, yaw=0, hidden=False, body="manny", pose=None):
        """pose="sit": seated (make_sit_idle.py), hips at about 50 cm, feet flat; stand them on the seat's back half.
        pose="floor": down on the floor, legs out in front (about 90 cm of them ahead of `at`).
        pose="hold": standing, hands folded in front (someone waiting, at a wake).
        pose="kneel": on both knees, shins back along the floor (about 45 cm of them behind `at`).
        pose="lie": on her back under a blanket (only the head shows), eyes shut: `at` is the point under her heels (z: the
        bed), yaw where her head lies (tools/blender/patient.py is the blanket and pillow)."""
        self._new(name)
        self.people[name] = dict(at=at, yaw=yaw, hidden=hidden, body=body, pose=pose)

    def thing(self, name, at, verb, size=(20, 20, 20), mat="paper", shape="box", hold=0.0, enabled=True,
              hidden=False, radius=0.0, prompt_z=20, fact_key="", sound=None, look=None):
        """look=(model kind, facing N/S/E/W): stands that model on the floor here (sets_a.thing_parts), when the name
        alone would guess wrong."""
        self._new(name)
        self.things[name] = dict(at=at, verb=verb, size=size, mat=mat, shape=shape, hold=hold, enabled=enabled,
                                 hidden=hidden, radius=radius, prompt_z=prompt_z, fact=fact_key, sound=sound, look=look)

    def reserve(self, lo, hi):
        """Mark a box as taken (an existing prop in a hand-built map): dressing keeps clear of it."""
        self.reserved.append((lo, hi))

    def build_extras(self, folder="Dressing"):
        """Hand-built maps: spawn only this chapter's props, lamps, things to look at and life into the level that
        is already loaded (no rooms, player or director). Re-runnable: removes its own folder first."""
        if unreal is None:
            print(f"OK extras {self.map}: {len(self.props)} props, {len(self.things)} things, {len(self.walkers)} walkers, {len(self.motions)} motions")
            return
        b = _Builder(self)
        for a in b.actors.get_all_level_actors():
            if str(a.get_folder_path()).startswith(folder):
                b.actors.destroy_actor(a)
        b.extras(folder)

    def point(self, name, at, yaw=0):
        self._new(name)
        self.points[name] = dict(at=at, yaw=yaw)

    def camera(self, name, at, look_at, focal=30.0):
        self._new(name)
        self.cameras[name] = dict(at=at, look_at=look_at, focal=focal)

    def player(self, at, yaw=0, speed=120.0, body=None):
        self.player_at = dict(at=at, yaw=yaw, speed=speed, body=body or ("quinn" if self.pov in ("Rhea", "Maya", "Mum") else "manny"))

    # ---------------- beats ----------------
    def label(self, name):
        self._label = name

    def _beat(self, kind, **kw):
        b = dict(kind=kind, label=self._label, requires=list(kw.pop("requires", ()) or ()), **kw)
        self._label = None
        self.beats.append(b)

    def card(self, text, requires=()):
        self._beat("Card", text=text, requires=requires)

    def use(self, thing, effects=(), requires=(), show=(), hide=()):
        self._beat("Use", target=thing, effects=list(effects), requires=requires, show=list(show), hide=list(hide))

    def lines(self, lines, camera=None, effects=(), requires=(), show=(), hide=()):
        self._beat("Lines", lines=list(lines), camera=camera, effects=list(effects), requires=requires, show=list(show), hide=list(hide))

    def choice(self, prompt, options, timer=0.0, silence=None, aegis=False, camera=None, requires=(), show=(), hide=()):
        self._beat("Choice", text=prompt, options=list(options), timer=float(timer), silence=-1 if silence is None else silence,
                   aegis=aegis, camera=camera, requires=requires, show=list(show), hide=list(hide))

    def phone(self, contact, messages, typed=False, camera=None, requires=()):
        self._beat("Phone", text=contact, lines=list(messages), typed=typed, camera=camera, requires=requires)

    def effect(self, effects, requires=()):
        self._beat("Effect", effects=list(effects), requires=requires)

    def goto(self, label, requires=()):
        self._beat("Goto", goto=label, requires=requires)

    def teleport(self, point, requires=(), show=(), hide=()):
        self._beat("Teleport", teleport_to=point, requires=requires, show=list(show), hide=list(hide))

    def fix_bands(self):
        self._beat("FixBands")

    def end(self, next=None, requires=()):
        self._beat("End", next_level=next, requires=requires)

    # ---------------- checking ----------------
    def _new(self, name):
        for d in ("rooms", "props", "people", "things", "points", "cameras", "grounds", "walkers", "motions", "doors"):
            if name in getattr(self, d, {}):
                raise ValueError(f"name {name!r} used twice")

    def check(self):
        errors = []
        actors = set(self.props) | set(self.people) | set(self.things) | set(self.points) | set(self.cameras) | \
            set(self.walkers) | set(self.motions) | set(self.doors) | {l["name"] for l in self.lights if l["name"]} | \
            {w["name"] for w in self.windows if w.get("name")}
        for n, t in self.things.items():
            for lamp in t.get("toggle", []):
                if lamp not in actors:
                    errors.append(f"switch {n}: lamp {lamp!r} unknown (name it with lamp(..., name=))")
        for n, m in self.motions.items():
            if m["light"] and m["light"] not in actors:
                errors.append(f"motion {n}: light {m['light']!r} unknown")
        labels = {b["label"] for b in self.beats if b["label"]}
        if not self.player_at:
            errors.append("no player()")
        if not self.beats or self.beats[-1]["kind"] != "End":
            errors.append("the last beat must be end()")

        def conds(cs, where):
            for c in cs:
                k = c["key"]
                if k.startswith("band."):
                    m = k[5:]
                    if c["value"] not in BANDS.get(m, []):
                        errors.append(f"{where}: band {k}={c['value']}")
                elif not (k.startswith(("scene.", "state.", "flag.", "run.", "band."))):
                    errors.append(f"{where}: fact key {k!r} should start scene./state./flag./run.")

        def effs(es, where):
            for e in es:
                if "metric" in e and e["metric"] not in METRICS:
                    errors.append(f"{where}: metric {e['metric']}")
                if "key" in e and not e["key"].startswith(("scene.", "state.", "flag.", "run.")):
                    errors.append(f"{where}: fact key {e['key']!r}")

        for i, b in enumerate(self.beats):
            w = f"beat {i} ({b['kind']})"
            conds(b["requires"], w)
            effs(b.get("effects", []), w)
            for n in b.get("show", []) + b.get("hide", []):
                if n not in actors:
                    errors.append(f"{w}: show/hide {n!r} unknown")
            if b["kind"] == "Use" and b["target"] not in self.things and b["target"] not in self.doors:
                errors.append(f"{w}: thing {b['target']!r} unknown")
            if b.get("camera") and b["camera"] not in self.cameras:
                errors.append(f"{w}: camera {b['camera']!r} unknown")
            if b["kind"] == "Teleport" and b["teleport_to"] not in self.points:
                errors.append(f"{w}: point {b['teleport_to']!r} unknown")
            if b["kind"] == "Goto" and b["goto"] not in labels:
                errors.append(f"{w}: label {b['goto']!r} unknown")
            if b["kind"] == "End" and b["next_level"] and b["next_level"] not in RUNNING_ORDER:
                errors.append(f"{w}: next {b['next_level']!r} not in RUNNING_ORDER")
            if b["kind"] == "Card" and not b["text"]:
                errors.append(f"{w}: empty card")
            for l in b.get("lines", []):
                conds(l["requires"], w)
                for n in l["show"] + l["hide"]:
                    if n not in actors:
                        errors.append(f"{w}: line show/hide {n!r} unknown")
                if not l["text"]:
                    errors.append(f"{w}: empty line")
            if b["kind"] == "Choice":
                if not b["options"]:
                    errors.append(f"{w}: no options")
                if b["timer"] > 0 and not (0 <= b["silence"] < len(b["options"])):
                    errors.append(f"{w}: a timed choice needs silence=<index of its silent option>")
                for o in b["options"]:
                    conds(o["requires"], w)
                    effs(o["effects"], w)
                    if o["goto"] and o["goto"] not in labels:
                        errors.append(f"{w}: option goto {o['goto']!r} unknown")
        rs = list(self.rooms.items())
        for i, (a, r) in enumerate(rs):
            for bname, s in rs[i + 1:]:
                if r["x0"] < s["x1"] and s["x0"] < r["x1"] and r["y0"] < s["y1"] and s["y0"] < r["y1"]:
                    errors.append(f"rooms {a} and {bname} overlap (share a wall line instead)")
        for n, t in self.things.items():
            x, y, z = t["at"]
            inside = [r for r in list(self.rooms.values()) + list(self.grounds.values()) if r["x0"] <= x <= r["x1"] and r["y0"] <= y <= r["y1"]]
            if not inside:
                errors.append(f"thing {n} at {t['at']} is in no room or ground")
            if z > 180:
                errors.append(f"thing {n} is too high to reach ({z} cm)")
        return errors

    # ---------------- building ----------------
    def entry(self):
        """The door she came in by: a start room with no way in (no opening on its walls) gets one, shut, on a clear
        outside wall, the longest first, nearest its middle (Ch17: a sealed box read as nowhere she could have come from).
        Vehicles are skipped. Returns the door's name, or None."""
        if not self.player_at:
            return None
        px, py = self.player_at["at"][:2]
        name, r = next(((n, r) for n, r in self.rooms.items() if r["x0"] <= px <= r["x1"] and r["y0"] <= py <= r["y1"]), (None, None))
        if r is None or name in ("Ambulance",) \
                or any(o["room"] == name for o in self.openings):
            return None
        wall = {"E": r["x1"], "W": r["x0"], "N": r["y1"], "S": r["y0"]}
        span = {s: (r["y0"], r["y1"]) if s in "EW" else (r["x0"], r["x1"]) for s in "NSEW"}
        inward = {"E": -1, "W": 1, "N": -1, "S": 1}

        def shared(s):   # another room on the far side of this wall: a door there would open into it
            for n, o in self.rooms.items():
                if n == name:
                    continue
                far = {"E": o["x0"], "W": o["x1"], "N": o["y0"], "S": o["y1"]}[s]
                lo, hi = (o["y0"], o["y1"]) if s in "EW" else (o["x0"], o["x1"])
                if abs(far - wall[s]) < 30 and lo < span[s][1] and span[s][0] < hi:
                    return True
            return False

        def box(s, a, depth=60):   # the door's apron on the floor plan: 20 cm either side of its leaf, 60 cm into the room (it stays shut)
            w0, w1 = sorted((wall[s], wall[s] + inward[s] * depth))
            return (w0, a - 20, w1, a + 120) if s in "EW" else (a - 20, w0, a + 120, w1)

        def decor(n, p):   # dressing hung on the wall (a frame, a clock, a notice): the door takes its place
            return ("_Sig" in n or "_Decor" in n) and min(p["lo"][2], p["hi"][2]) >= 60

        def blocking(s, a):
            """None if the door fits at a; else the props in its way (empty if a window, a story point or a fixture is)."""
            x0, y0, x1, y1 = box(s, a)
            if any(w["room"] == name and w["side"] == s and w["a"] < a + 120 and a - 20 < w["b"] for w in self.windows):
                return []
            pts = [t["at"][:2] for t in self.things.values()] + [p["at"][:2] for p in self.people.values()] + \
                  [p["at"][:2] for p in self.points.values()] + [c["at"][:2] for c in self.cameras.values()] + [(px, py)]
            pts += [d["hinge"] for d in self.doors.values()]
            if any(x0 - 30 < x < x1 + 30 and y0 - 30 < y < y1 + 30 for x, y in pts):
                return []
            hit = []
            q0, r0, q1, r1 = box(s, a, 150)   # her way in: nothing over knee height in the 1.5 m before it (Ch05: behind the counter; Ch07: a sofa's back)
            q0, q1 = (q0, q1) if s in "EW" else (q0 + 20, q1 - 20)
            r0, r1 = (r0 + 20, r1 - 20) if s in "EW" else (r0, r1)
            for n, p in self.props.items():
                (ax, ay, az), (bx, by, bz) = p["lo"], p["hi"]
                if min(az, bz) < 60 and max(az, bz) > 30 and q0 < max(ax, bx) and min(ax, bx) < q1 and r0 < max(ay, by) and min(ay, by) < r1:
                    return []
            if any(q0 - 40 < t["at"][0] < q1 + 40 and r0 - 40 < t["at"][1] < r1 + 40 and t["at"][2] < 60 for t in self.things.values()):
                return []    # a thing on the floor there (Ch05: the leaflet rack stood in front of it)
            for n, p in self.props.items():
                (ax, ay, az), (bx, by, bz) = p["lo"], p["hi"]
                if min(az, bz) < 210 and x0 < max(ax, bx) and min(ax, bx) < x1 and y0 < max(ay, by) and min(ay, by) < y1:
                    if not decor(n, p):
                        return []
                    hit.append(n)
            for n, m in self.motions.items():   # a curtain sways from the wall (Ch04: one hung over the new door); anything else moving there blocks
                x, y = m["at"][:2]
                r = (m["size"] or (60,))[0] / 2
                if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
                    if m["kind"] != "sway":
                        return []
                    hit.append(n)
            return None if not hit else hit

        for s in sorted("NSEW", key=lambda s: -(span[s][1] - span[s][0])):
            if shared(s):
                continue
            lo, hi = span[s][0] + 40, span[s][1] - 140
            mid = (span[s][0] + span[s][1]) / 2 - 50
            for a in sorted(range(int(lo), int(hi) + 1, 10), key=lambda a: abs(a - mid)):
                hit = blocking(s, a)
                if hit is None or hit:
                    for n in hit or ():
                        (self.props if n in self.props else self.motions).pop(n)
                    door = f"{name}Entry"
                    self.opening(name, s, a, a + 100)
                    hinge = (wall[s], a) if s in "EW" else (a, wall[s])
                    self.door(door, hinge, width=100, height=210, yaw=90 if s in "EW" else 0, enabled=False)
                    # its timber (tools/blender/smalls.py door_frame: a 95 x 207 opening in a 120 x 220 outline, linings for a
                    # 16 cm wall) stretched to the 100 x 210 opening through this 10 cm wall: a bare leaf in the plaster read unfinished
                    c, mid = wall[s] - inward[s] * 5, a + 50
                    if s in "EW":
                        lo, hi = (c - 6.1, mid - 63.4, 0), (c + 6.1, mid + 63.4, 223)
                    else:
                        lo, hi = (mid - 63.4, c - 6.1, 0), (mid + 63.4, c + 6.1, 223)
                    self.prop(f"{door}Frame", lo, hi, "white", shape=f"/Game/Custom/Models/lsw_door_frame/@{90 if s in 'EW' else 0}!")
                    return door
        return None

    def build(self):
        self.entry()
        errors = self.check()
        if errors:
            raise SystemExit(f"{self.map}: {len(errors)} problem(s):\n  " + "\n  ".join(errors))
        if unreal is None:
            print(f"OK {self.map}: {len(self.rooms)} rooms, {len(self.things)} things, {len(self.people)} people, {len(self.beats)} beats")
            return
        _Builder(self).run()


def near_camera(points, cameras, clear=150.0):
    """True if a walker's loop (points, back to the first) comes within `clear` cm of any camera, on the ground plan."""
    loop = [p[:2] for p in points] + [points[0][:2]]
    for c in cameras:
        cx, cy = c["at"][:2]
        for (ax, ay), (bx, by) in zip(loop, loop[1:]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((cx - ax) * dx + (cy - ay) * dy) / (dx * dx + dy * dy or 1)))
            if ((ax + t * dx - cx) ** 2 + (ay + t * dy - cy) ** 2) ** 0.5 < clear:
                return True
    return False


class _Builder:
    def __init__(self, ch):
        self.ch = ch
        self.actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.eal = unreal.EditorAssetLibrary
        self.cube = unreal.load_asset("/Engine/BasicShapes/Cube")
        self.cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder")
        self.made = {}
        self.mats = {}
        self.parts = {}
        self.placed = []  # every actor place() labelled, in order: what a call just built is placed[n:]

    def mat(self, name):
        if name in self.mats:
            return self.mats[name]
        path = f"/Game/Chapters/Materials/MI_{name}"
        if self.eal.does_asset_exist(path):
            mi = unreal.load_asset(path)
            if name in MATERIALS and name not in TEXTURED and name not in ("screen", "day"):  # a flat colour retuned in MATERIALS since it was made (screen, day: pictures, screen_material.py)
                col = MATERIALS[name][0]
                was = unreal.MaterialEditingLibrary.get_material_instance_vector_parameter_value(mi, "Color")
                if max(abs(was.r - col[0]), abs(was.g - col[1]), abs(was.b - col[2])) > 1e-3:
                    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*col, 1))
                    self.eal.save_asset(path, only_if_is_dirty=False)   # a Python edit leaves the package clean
        elif name == "print":                # a typed page (Scripts/make_print.py) for the forms, letters and notices she reads
            mi = self._print(path)
        elif name in TEXTURED and self.eal.does_asset_exist("/Game/Chapters/Materials/M_SurfaceTex"):
            mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(f"MI_{name}", "/Game/Chapters/Materials",
                                                                         unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            mi.set_editor_property("parent", unreal.load_asset("/Game/Chapters/Materials/M_SurfaceTex"))
            tex, tint, tile, rough, colour, relief = TEXTURED[name]
            mel = unreal.MaterialEditingLibrary
            for p, suffix in (("BaseTex", "_B"), ("NormalTex", "_N"), ("ORMTex", "_ORM")):
                mel.set_material_instance_texture_parameter_value(mi, p, unreal.load_asset(tex + suffix))
            mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1))
            mel.set_material_instance_vector_parameter_value(mi, "TileSize", unreal.LinearColor(tile, tile, tile, 0))
            mel.set_material_instance_scalar_parameter_value(mi, "RoughnessScale", rough)
            mel.set_material_instance_scalar_parameter_value(mi, "TextureColour", colour)
            mel.set_material_instance_scalar_parameter_value(mi, "NormalAmount", relief)
            self.eal.save_asset(path)
        else:
            mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(f"MI_{name}", "/Game/Chapters/Materials",
                                                                         unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            mi.set_editor_property("parent", unreal.load_asset("/Game/Prologue/Materials/M_Surface"))
            col, rough, metal, glow = MATERIALS[name]
            mel = unreal.MaterialEditingLibrary
            mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*col, 1))
            mel.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
            mel.set_material_instance_scalar_parameter_value(mi, "Metallic", float(metal))
            if glow:
                mel.set_material_instance_vector_parameter_value(mi, "Emissive", unreal.LinearColor(*glow, 1))
            self.eal.save_asset(path)
        self.mats[name] = mi
        return mi

    @staticmethod
    def _sheet(label, mat, size, shape="box"):
        """A flat sheet of paper (a form, a notice, a ticket) is printed, not blank: material "print". Photos and music aren't."""
        flat = mat == "paper" and shape == "box" and min(size) <= 2 and not any(k in label for k in ("Photo", "Music"))
        return "print" if flat else mat

    def _print(self, path):
        """MI_print: assets/art/print/print_page.png as the paper's colour, matte. Built once, on first use."""
        import os
        d, mel, tools = "/Game/Chapters/Materials", unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
        task = unreal.AssetImportTask()
        for k, v in (("filename", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "art", "print", "print_page.png")),
                     ("destination_path", d), ("destination_name", "T_PrintPage"), ("replace_existing", True), ("automated", True), ("save", True)):
            task.set_editor_property(k, v)
        tools.import_asset_tasks([task])
        tex = unreal.load_asset(f"{d}/T_PrintPage")
        m = tools.create_asset("M_PrintTex", d, unreal.Material, unreal.MaterialFactoryNew())
        pic = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -400, 0)
        pic.set_editor_property("parameter_name", "Page")
        pic.set_editor_property("texture", tex)
        mel.connect_material_property(pic, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
        rough = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
        rough.set_editor_property("r", 0.9)
        mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
        m.set_editor_property("used_with_nanite", True)
        mel.recompile_material(m)
        self.eal.save_asset(f"{d}/M_PrintTex", only_if_is_dirty=False)
        mi = tools.create_asset("MI_print", d, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", m)
        self.eal.save_asset(path, only_if_is_dirty=False)
        return mi

    def place(self, a, label, folder):
        a.set_actor_label(label)
        a.set_folder_path(folder)
        self.placed.append(a)
        return a

    def look(self, a, name, t):
        """What an Interactable looks like: a model or parts in its box when its name says what it is (sets_a.thing_parts),
        attached so they hide, show and move with it; [] = nothing (a marker on someone, a cushion on a chair); else
        its own box or cylinder."""
        from sets_a import thing_parts  # here, not at the top: sets_a imports this module
        parts = thing_parts(self.ch, name, t)
        if parts is None:
            if t["shape"]:
                m = a.get_component_by_class(unreal.StaticMeshComponent)
                m.set_static_mesh(self.cyl if t["shape"] == "cylinder" else self.cube)
                a.set_actor_scale3d(unreal.Vector(*t["size"]) * 0.01)
                m.set_material(0, self.mat(self._sheet(name, t["mat"], t["size"], t["shape"])))
            return
        n = len(self.placed)
        for i, (lo, hi, mat, shape) in enumerate(parts):
            self.box(f"{name}_Look{i}", lo, hi, mat, "Things", shape)
        for p in self.placed[n:]:
            p.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            p.static_mesh_component.set_collision_profile_name("NoCollision")
            p.attach_to_actor(a, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)

    def box(self, label, lo, hi, mat, folder, shape="box"):
        if shape.startswith("/"):
            return self.mesh(label, lo, hi, folder, shape)
        lo, hi = unreal.Vector(*lo), unreal.Vector(*hi)
        a = self.actors.spawn_actor_from_class(unreal.StaticMeshActor, (lo + hi) * 0.5, unreal.Rotator())
        a.static_mesh_component.set_static_mesh(self.cyl if shape == "cylinder" else self.cube)
        a.set_actor_scale3d((hi - lo) * 0.01)
        a.static_mesh_component.set_material(0, self.mat(self._sheet(label, mat, (hi.x - lo.x, hi.y - lo.y, hi.z - lo.z), shape)))
        return self.place(a, label, folder)

    def prop(self, name, p, folder):
        """A chapter prop: built from parts in the same box when its name says what it is (sets_a.story_parts), the
        first part taking the name, the rest name_1, name_2... Anything else is one box."""
        from sets_a import story_parts  # here, not at the top: sets_a imports this module
        mats = look_at(self.ch, p["lo"], p["hi"]).get("mats", {})  # the place's own colours for wood, fabric...
        parts = [(lo, hi, mats.get(m, m), retint(s, mats)) for lo, hi, m, s in story_parts(self.ch, name, p) or [(p["lo"], p["hi"], p["mat"], p["shape"])]]
        for i, (lo, hi, mat, shape) in enumerate(parts[1:], 1):
            self.box(f"{name}_{i}", lo, hi, mat, folder, shape)
        lo, hi, mat, shape = parts[0]
        return self.box(name, lo, hi, mat, folder, shape)

    def mesh(self, label, lo, hi, folder, shape):
        """A model (Fab) in place of a box: shape "/Game/Path/Mesh@yaw[!][#tint]" (split_shape). Scaled uniformly to fit
        inside lo..hi, or with "!" stretched to fill it, centred, standing on the floor of the box, turned by yaw. It
        keeps its own materials, unless tinted: "#mat" puts one of MATERIALS over every slot (Poly Haven's monobloc is
        white, a getai's are red), "#Body=wood,Top=worktop" recolours the slots named (the Blender material names)."""
        import math
        path, yaw, stretch, tint = split_shape(shape)
        if path.endswith("/"):  # a folder: every mesh in it, one model in parts (a glTF import keeps doors, drawers apart)
            if path not in self.parts:
                reg = unreal.AssetRegistryHelpers.get_asset_registry()
                reg.scan_paths_synchronous([path.rstrip("/")], True)
                self.parts[path] = [unreal.load_asset(str(d.package_name)) for d in reg.get_assets_by_path(path.rstrip("/"), recursive=True)
                                    if str(d.asset_class_path.asset_name) == "StaticMesh"]
            ms = self.parts[path]
        else:
            ms = [unreal.load_asset(path)]
        if not ms or not all(isinstance(m, unreal.StaticMesh) for m in ms):  # missing: the plain box, never a failed build
            unreal.log_warning(f"chapter_kit: {path} is not a static mesh; {label} stays a box")
            return self.box(label, lo, hi, "metal", folder)
        bbs = [m.get_bounding_box() for m in ms]
        mn = unreal.Vector(min(b.min.x for b in bbs), min(b.min.y for b in bbs), min(b.min.z for b in bbs))
        mx = unreal.Vector(max(b.max.x for b in bbs), max(b.max.y for b in bbs), max(b.max.z for b in bbs))
        w, d, h = mx.x - mn.x, mx.y - mn.y, mx.z - mn.z
        turned = int(round(yaw / 90)) % 2
        if turned:
            w, d = d, w
        k = [(hi[i] - lo[i]) / max(v, 1e-3) for i, v in enumerate((w, d, h))]  # per world axis
        k = k if stretch else [min(k)] * 3
        sx, sy, sz = (k[1], k[0], k[2]) if turned else k                     # per model axis
        cx, cy = (mn.x + mx.x) / 2 * sx, (mn.y + mx.y) / 2 * sy
        r = math.radians(yaw)
        ox, oy = cx * math.cos(r) - cy * math.sin(r), cx * math.sin(r) + cy * math.cos(r)
        at = unreal.Vector((lo[0] + hi[0]) / 2 - ox, (lo[1] + hi[1]) / 2 - oy, lo[2] - mn.z * sz)
        slots = dict(t.split("=", 1) for t in tint.split(",") if "=" in t)
        first = None
        for i, m in enumerate(ms):
            a = self.actors.spawn_actor_from_class(unreal.StaticMeshActor, at, unreal.Rotator(yaw=yaw))
            a.static_mesh_component.set_static_mesh(m)
            a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
            for j, slot in enumerate(m.static_materials if tint else ()):
                name = slots.get(str(slot.material_slot_name)) if slots else tint
                if name:
                    a.static_mesh_component.set_material(j, self.mat(name))
            if any(k in path for k in ("_tree", "lsw_cab", "lsw_marquee", "lsw_gazebo")):  # a tree's collision is its whole crown: she
                # walks up to the trunk under it (the cab kit's hull would fill the cab: she walks up to the dash; a wake marquee's
                # sealed the tea urn inside it off the navmesh, Ch06)
                a.static_mesh_component.set_collision_profile_name("NoCollision")
            first = first or self.place(a, label, folder)
            if i:
                self.place(a, f"{label}_p{i}", folder)
        return first

    def light(self, cls, label, loc, rot, folder, kelvin, intensity, radius=None):
        a = self.actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=0))
        c = a.get_component_by_class(unreal.LightComponent)
        c.set_editor_property("intensity", intensity)
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", kelvin)
        if radius:
            c.set_editor_property("attenuation_radius", radius)
        return self.place(a, label, folder)

    NO_FITTINGS = {"jcd_ambulance"}  # a vehicle: no skirting, switches or sockets

    def wall(self, name, side, r, mat, floor=None):
        """A wall with this room's openings and windows cut out of it. Indoors (a ceiling over it) it gets what makes a
        wall lived with: skirting along the floor (the floor's own tile or timber; vinyl under carpet), a light switch
        beside each doorway, and a twin socket low on each wall long enough to want one."""
        x0, y0, x1, y1, h, t = r["x0"], r["y0"], r["x1"], r["y1"], r["h"], 10
        fit = floor and r["ceiling"] and r["place"] not in self.NO_FITTINGS
        outside = r["ceiling"] and self.ch.grounds and mat not in ("concrete", "brick")
        along = (x0, x1) if side in "NS" else (y0, y1)
        cuts = sorted([(o["a"], o["b"], 0, o["top"]) for o in self.ch.openings if o["room"] == name and o["side"] == side] +
                      [(w["a"], w["b"], w["z0"], w["z1"]) for w in self.ch.windows if w["room"] == name and w["side"] == side])

        def seg(a, b, z0, z1, i):
            if b - a < 1 or z1 - z0 < 1:
                return
            if side == "S":
                lo, hi = (a, y0 - t, z0), (b, y0, z1)
            elif side == "N":
                lo, hi = (a, y1, z0), (b, y1 + t, z1)
            elif side == "W":
                lo, hi = (x0 - t, a, z0), (x0, b, z1)
            else:
                lo, hi = (x1, a, z0), (x1 + t, b, z1)
            self.box(f"{name}_Wall{side}{i}", lo, hi, mat, f"Sets/{name}")
            if outside:   # seen from the street, a room is a building: concrete, not its own white paint
                ax, d = (1, -1) if side == "S" else (1, 1) if side == "N" else (0, -1) if side == "W" else (0, 1)
                edge = lo[ax] if d < 0 else hi[ax]
                slo = list(lo); shi = list(hi)
                slo[ax], shi[ax] = (edge - 1, edge) if d < 0 else (edge, edge + 1)
                if not any(o is not r and slo[0] < o["x1"] and shi[0] > o["x0"] and slo[1] < o["y1"] and shi[1] > o["y0"]
                           for o in self.ch.rooms.values()):
                    self.box(f"{name}_Skin{side}{i}", tuple(slo), tuple(shi), "concrete", f"Sets/{name}")
            if fit and z0 == 0:
                skirt(max(a, along[0]), min(b, along[1]), 0, 10, 1.2, "dark" if "carpet" in floor else floor, f"Skirt{i}")

        def skirt(a, b, z0, z1, d, m, label):  # a box on the room side of this wall, d cm proud of it
            if b - a < 1:
                return
            lo, hi = {"S": ((a, y0, z0), (b, y0 + d, z1)), "N": ((a, y1 - d, z0), (b, y1, z1)),
                      "W": ((x0, a, z0), (x0 + d, b, z1)), "E": ((x1 - d, a, z0), (x1, b, z1))}[side]
            self.box(f"{name}_{label}{side}", lo, hi, m, f"Sets/{name}")

        cursor, i = along[0] - (t if side in "NS" else 0), 0
        for a, b, z0, z1 in cuts:
            seg(cursor, a, 0, h, i); i += 1
            seg(a, b, 0, z0, i); i += 1          # under a window
            seg(a, b, z1, h, i); i += 1          # over a door or window
            cursor = b
        seg(cursor, along[1] + (t if side in "NS" else 0), 0, h, i)
        if not fit:
            return
        for n, (a, b, z0, z1) in enumerate(c for c in cuts if c[2] == 0):   # doorways: the switch on the latch side
            u = a - 22 if a - 30 > along[0] else b + 14
            skirt(u, u + 8.6, 128, 136.6, 0.9, "white", f"Switch{n}_")
            skirt(u + 3.3, u + 5.3, 130, 134.6, 1.4, "dark", f"Rocker{n}_")
        if along[1] - along[0] >= 250:                                       # a twin socket where nothing is cut
            k = zlib.crc32(f"{name}{side}".encode()) % 1000 / 1000
            u = along[0] + 40 + k * (along[1] - along[0] - 95)
            if not any(a - 20 < u < b + 20 for a, b, _, _ in cuts):
                skirt(u, u + 14.6, 30, 38.6, 0.9, "white", "Socket")
                for j in (0, 1):
                    skirt(u + 3 + j * 6, u + 5.6 + j * 6, 32.5, 36, 1.3, "dark", f"Pins{j}_")

    def run(self):
        ch = self.ch
        path = f"/Game/Maps/{ch.map}"
        if self.eal.does_asset_exist(path):
            world = unreal.EditorLoadingAndSavingUtils.load_map(path)
            for a in self.actors.get_all_level_actors():
                self.actors.destroy_actor(a)
        else:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(path)
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        made = self.made
        for name, r in ch.rooms.items():
            look = PLACES.get(r["place"], {})
            self.box(f"{name}_Floor", (r["x0"] - 10, r["y0"] - 10, -10), (r["x1"] + 10, r["y1"] + 10, 0), look.get("floor", r["floor"]), f"Sets/{name}")
            if r["ceiling"]:
                self.box(f"{name}_Ceiling", (r["x0"] - 10, r["y0"] - 10, r["h"]), (r["x1"] + 10, r["y1"] + 10, r["h"] + 10),
                         look.get("ceiling", "white"), f"Sets/{name}")
            for side in "NSEW":
                self.wall(name, side, r, look.get("walls", r["walls"]), look.get("floor", r["floor"]))
            if LIGHTS.get(r["light"]):
                k, i = LIGHTS[r["light"]]
                k = look.get("kelvin", k)
                span = max(r["x1"] - r["x0"], r["y1"] - r["y0"])
                # walls of a small room are close to its light and came up blown out at fixed exposure (Leo's kitchen,
                # the ambulance): a room under ROOM_REF across gets less, as a real one has fewer fittings
                i *= min(1.0, max(0.45, ((r["x1"] - r["x0"] + r["y1"] - r["y0"]) / 2 / ROOM_REF) ** 1.5))
                top = self.light(unreal.PointLight, f"{name}_Light", ((r["x0"] + r["x1"]) / 2, (r["y0"] + r["y1"]) / 2, r["h"] - 20), (0, 0, 0),
                                 f"Sets/{name}", k, i * CEILING_SHARE, span * 1.4)
                top.get_component_by_class(unreal.LightComponent).set_editor_property("source_radius", 25.0)  # soft shadows
                # a lamp-height light from one corner, so faces and furniture have a lit side and a shadow side (rooms lit by
                # a day window already have one)
                if not any(w["room"] == name and w["time"] == "day" for w in ch.windows):
                    ix, iy = min(80, (r["x1"] - r["x0"]) / 4), min(80, (r["y1"] - r["y0"]) / 4)
                    self.light(unreal.PointLight, f"{name}_Side", (r["x0"] + ix, r["y1"] - iy, 150), (0, 0, 0), f"Sets/{name}",
                               k - 300, i * SIDE_SHARE, span * 1.2)
        mode, faces, clear, bounds = self.outlook()
        self.mode = mode
        for w in ch.windows:
            r = ch.rooms[w["room"]]
            s, a, b = w["side"], w["a"], w["b"]
            glass = {"S": ((a, r["y0"] - 4, w["z0"]), (b, r["y0"] - 2, w["z1"])), "N": ((a, r["y1"] + 2, w["z0"]), (b, r["y1"] + 4, w["z1"])),
                     "W": ((r["x0"] - 4, a, w["z0"]), (r["x0"] - 2, b, w["z1"])), "E": ((r["x1"] + 2, a, w["z0"]), (r["x1"] + 4, b, w["z1"]))}[s]
            if w in clear:
                self.window_frame(w, r)       # open: the city beyond
            else:
                self.box(f"{w['room']}_Window{s}{a}", glass[0], glass[1], w["time"], f"Sets/{w['room']}")
                self.window_frame(w, r)       # frosted glass in its frame: another set lies outside (a bare pane read as a white board)
                f, inn = f"Sets/{w['room']}", {"N": r["y1"], "S": r["y0"], "E": r["x1"], "W": r["x0"]}[s]
                d = 1 if s in "SW" else -1                                 # into the room
                v0, v1 = sorted((inn + 2 * d, inn + 4 * d))
                drop = 0.4 if w["time"] == "day" else 1.0  # a roller blind 40% down (the bare pane read as a white board); at night drawn
                cloth = "linen" if w["time"] == "day" else "fab_slate"   # right down, in a darker cloth (a dark pane under it read as a board too)
                for n, (z0, z1, m) in enumerate(((w["z1"] - drop * (w["z1"] - w["z0"]) + 2, w["z1"] - 5, cloth),
                                                  (w["z1"] - drop * (w["z1"] - w["z0"]), w["z1"] - drop * (w["z1"] - w["z0"]) + 2, "metal"))):
                    lo, hi = ((a + 5, v0, z0), (b - 5, v1, z1)) if s in "NS" else ((v0, a + 5, z0), (v1, b - 5, z1))
                    self.box(f"{w['room']}_Blind{s}{a}_{n}", lo, hi, m, f)
            if w["time"] == "day":
                # just inside the room, the window's own size: it used to sit inside the 2 cm pane, which shadowed it
                inward = {"S": (0, 6), "N": (0, -6), "W": (6, 0), "E": (-6, 0)}[s]
                face = {"S": r["y0"], "N": r["y1"], "W": r["x0"], "E": r["x1"]}[s]
                mid = ((face if s in "WE" else (a + b) / 2) + inward[0], (face if s in "NS" else (a + b) / 2) + inward[1], (w["z0"] + w["z1"]) / 2)
                yaw = {"S": 90, "N": -90, "W": 0, "E": 180}[s]
                day = self.light(unreal.RectLight, f"{w['room']}_Daylight{s}{a}", mid, (0, yaw, 0), f"Sets/{w['room']}", 6000, 20.0)
                dc = day.get_component_by_class(unreal.RectLightComponent)
                dc.set_editor_property("source_width", float(b - a - 10))
                dc.set_editor_property("source_height", float(w["z1"] - w["z0"] - 10))
                # a day-windowed room has no corner lamp: this is its key light. 10 nits is about the 20 cd it was built
                # with (a 2 x 1.2 m window); at 2 nits the room went dark
                dc.set_editor_property("intensity_units", unreal.LightUnits.NITS)
                dc.set_editor_property("intensity", 10.0)
                if w.get("name"):
                    made[w["name"]] = day
        for name, g in ch.grounds.items():
            self.box(name, (g["x0"], g["y0"], -10), (g["x1"], g["y1"], 0), PLACES.get(g["place"], {}).get("floor", g["mat"]), f"Sets/{name}")
        if mode:   # a verge under the whole set, just below its floors: a 1 m gap between Ch06's void deck and
            # hawker centre showed the night sky below, a dark trench
            self.box("SetVerge", (bounds[0], bounds[1], -3), (bounds[2], bounds[3], -1), "g_grass", "Sets")
        if mode:
            self.light(unreal.DirectionalLight, "Sky", (0, 0, 1000), (self.sun(mode)[2], 40, 0), "Sets", *self.sun(mode)[:2])
            self.skyline("Sets/Skyline", mode)
            self.city("Sets/City", mode, faces, bounds)
        for n, l in enumerate(ch.lights):
            a = self.light(unreal.PointLight, l["name"] or f"Lamp{n}", l["at"], (0, 0, 0), "Sets", l["kelvin"], l["intensity"], l["radius"])
            a.get_component_by_class(unreal.LightComponent).set_editor_property("specular_scale", l.get("specular", 1.0))
            if l["name"]:
                made[l["name"]] = a
        for name, p in ch.props.items():
            made[name] = self.prop(name, p, "Props")
            if p.get("hidden"):
                made[name].set_actor_hidden_in_game(True)
        idle = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
        poses = {k: unreal.load_asset(f"/Game/Characters/Mannequins/Anims/Unarmed/{v}") for k, v in
                 (("sit", "MM_SitIdle"), ("floor", "MM_FloorSit"), ("hold", "MM_IdleHold"), ("kneel", "MM_Kneel"))}   # Scripts/make_sit_idle.py
        for name, p in ch.people.items():
            x, y, z = (tuple(p["at"]) + (0,))[:3]  # z < 0 sinks someone to seat height (in a car)
            anim = poses.get(p.get("pose")) or idle
            rot, loc = (lying(p["yaw"], (x, y, z)) if p.get("pose") == "lie" else
                        (unreal.Rotator(yaw=p["yaw"] - 90), unreal.Vector(x, y, z)))
            a = spawn_cast(self.actors, cast_of(name, ch.map), name, loc, rot, anim, asleep=p.get("pose") == "lie")
            if p["hidden"]:
                a.set_actor_hidden_in_game(True)
            made[name] = self.place(a, name, "People")
        for name, t in ch.things.items():
            a = self.actors.spawn_actor_from_class(unreal.Interactable, unreal.Vector(*t["at"]), unreal.Rotator())
            self.look(a, name, t)
            a.set_editor_property("verb", unreal.Text(t["verb"]))
            a.set_editor_property("hold_time", float(t["hold"]))
            a.set_editor_property("enabled", t["enabled"])
            a.set_editor_property("fact", t["fact"])
            a.set_editor_property("prompt_offset", unreal.Vector(0, 0, t["prompt_z"]))
            a.set_editor_property("use_radius_override", float(t["radius"]))
            self.touch(a, name, t)
            if t.get("examine"):
                a.set_editor_property("examine_line", unreal.Text(t["examine"]))
            if t.get("repeatable"):
                a.set_editor_property("repeatable", True)
            if t["hidden"]:
                a.set_actor_hidden_in_game(True)
            made[name] = self.place(a, name, "Things")
        for name, t in ch.things.items():
            if t.get("toggle"):
                made[name].set_editor_property("toggle_on_use", [made[n] for n in t["toggle"]])
        self.life()
        for name, p in ch.points.items():
            x, y = p["at"][:2]
            made[name] = self.place(self.actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, 92), unreal.Rotator(yaw=p["yaw"])), name, "Points")
        for name, c in ch.cameras.items():
            at, look = unreal.Vector(*c["at"]), unreal.Vector(*c["look_at"])
            a = self.actors.spawn_actor_from_class(unreal.CineCameraActor, at, unreal.MathLibrary.find_look_at_rotation(at, look))
            cc = a.get_cine_camera_component()
            fb = cc.get_editor_property("filmback")
            fb.set_editor_property("sensor_width", 36.0)
            fb.set_editor_property("sensor_height", 20.25)
            cc.set_editor_property("filmback", fb)
            cc.set_editor_property("current_focal_length", c["focal"])
            cc.set_editor_property("current_aperture", 2.8)  # the person in focus, the room soft behind them
            fs = cc.get_editor_property("focus_settings")
            fs.set_editor_property("manual_focus_distance", (look - at).length())
            cc.set_editor_property("focus_settings", fs)
            made[name] = self.place(a, name, "Cameras")

        # the navmesh the self-play walks (built at runtime: RecastNavMesh RuntimeGeneration=Dynamic)
        areas_all = {**ch.rooms, **ch.grounds}
        areas = list(areas_all.values())
        x0, y0 = min(a["x0"] for a in areas) - 100, min(a["y0"] for a in areas) - 100
        x1, y1 = max(a["x1"] for a in areas) + 100, max(a["y1"] for a in areas) + 100
        nav = self.actors.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, 150), unreal.Rotator())
        nav.set_actor_scale3d(unreal.Vector((x1 - x0) / 200, (y1 - y0) / 200, 2.0))
        self.place(nav, "NavBounds", "Logic")
        # one room tone for the chapter (audio.md: no score, the world's own sound)
        amb = ch.ambience or ("street" if ch.sky_mode else "room")
        if amb == "street" and ch.sky_mode == "night":
            amb = "street_night"  # insects and distant traffic, not the day's street
        if amb != "none":
            s = self.actors.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, 150), unreal.Rotator())
            ac = s.get_component_by_class(unreal.AudioComponent)
            ac.set_sound(unreal.load_asset(f"/Game/Audio/amb_{amb}"))
            ac.set_editor_property("volume_multiplier", 0.7)
            self.place(s, "Ambience", "Logic")
        beds = [(n, a["x0"], a["y0"], a["x1"], a["y1"], PLACES[a["place"]]["sound"]) for n, a in areas_all.items()
                if PLACES.get(a.get("place"), {}).get("sound")] + ch.beds
        if not amb.startswith("street"):   # an open window lets the street in, softly, at its own hour
            for w in ch.windows:
                r = ch.rooms.get(w["room"])
                if r and f"{w['room']}_Outside" not in {b[0] for b in beds}:
                    beds.append((f"{w['room']}_Outside", r["x0"], r["y0"], r["x1"], r["y1"],
                                 "amb_street_night" if w["time"] == "night" else "amb_street", 0.3))
        for n, bx0, by0, bx1, by1, snd, *vol in beds:
            if snd == f"amb_{amb}":         # the chapter's own tone already fills it
                continue
            if not unreal.EditorAssetLibrary.does_asset_exist(f"/Game/Audio/{snd}"):
                unreal.log_warning(f"BED {n}: /Game/Audio/{snd} not imported, skipped")
                continue
            hx, hy = (bx1 - bx0) / 2, (by1 - by0) / 2
            s = self.actors.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(bx0 + hx, by0 + hy, 150), unreal.Rotator())
            ac = s.get_component_by_class(unreal.AudioComponent)
            ac.set_sound(unreal.load_asset(f"/Game/Audio/{snd}"))
            att = unreal.SoundAttenuationSettings()
            att.set_editor_property("attenuation_shape", unreal.AttenuationShape.BOX)
            att.set_editor_property("attenuation_shape_extents", unreal.Vector(hx, hy, 300))
            att.set_editor_property("falloff_distance", 350)   # fades over a doorway's few steps
            att.set_editor_property("spatialize", False)       # a bed you stand in, not a point
            ac.set_editor_property("override_attenuation", True)
            ac.set_editor_property("attenuation_overrides", att)
            ac.set_editor_property("volume_multiplier", vol[0] if vol else 0.85)  # the place over its room tone (0.7)
            self.place(s, f"Bed_{n}", "Logic")
        pl = ch.player_at
        x, y = pl["at"][:2]
        player = self.actors.spawn_actor_from_class(unreal.EveningCharacter, unreal.Vector(x, y, 92), unreal.Rotator(yaw=pl["yaw"]))
        player.set_editor_property("meta_human_class", cast_class(cast_of(ch.pov, ch.map)))
        player.set_editor_property("locomotion", unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run"))
        player.set_editor_property("walk_speed", float(pl["speed"]))
        player.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.PLAYER0)
        self.place(player, ch.pov, "Logic")

        director = self.actors.spawn_actor_from_class(unreal.StoryChapter, unreal.Vector(0, 0, 300), unreal.Rotator())
        self.place(director, "StoryChapter", "Logic")
        director.set_editor_property("player", player)
        director.set_editor_property("chapter_title", unreal.Text(ch.title))
        director.set_editor_property("music", ch.music)
        director.set_editor_property("pov", ch.pov)
        director.set_editor_property("beats", [self.beat(b) for b in ch.beats])
        unreal.EditorLoadingAndSavingUtils.save_map(world, path)
        print(f"CHAPTER built {ch.map}: {len(ch.beats)} beats")

    def vehicle(self, name, m, size):
        """A set's passing car, bus or train car (Chapter.motion kinds) as the real thing (streetlife): `at` is the
        old box's centre, so the ground (or the rail head) is half its height below."""
        import streetlife
        size = m["size"] or size
        at, off = unreal.Vector(*m["at"]), unreal.Vector(*m["offset"])
        g = unreal.Vector(at.x, at.y, at.z - size[2] / 2)
        # never through a room: keep the stretch of the route that is clear of every room (a car's half-width off its
        # walls), the longest one, at the same speed
        half, n, mid = size[1] / 2 + 40, 60, g + off * 0.5
        rooms = [r for r in self.ch.rooms.values() if not (r["x0"] < mid.x < r["x1"] and r["y0"] < mid.y < r["y1"])]  # not its own (a platform)
        free = [not any(r["x0"] - half < g.x + off.x * t / n < r["x1"] + half and r["y0"] - half < g.y + off.y * t / n < r["y1"] + half
                        for r in rooms) for t in range(n + 1)]
        runs, t0 = [], None
        for t, f in enumerate(free + [False]):
            if f and t0 is None:
                t0 = t
            elif not f and t0 is not None:
                runs.append((t0, t - 1))
                t0 = None
        a, b = max(runs, key=lambda r: r[1] - r[0]) if runs else (0, n)
        if (a, b) != (0, n):
            g, off, m = g + off * (a / n), off * ((b - a) / n), dict(m, period=m["period"] * max(b - a, 1) / n)
        kw = dict(period=m["period"], gap=m["gap"], phase=m["phase"], folder="Life")
        if m["kind"] == "car":
            return streetlife.car(name, g, g + off, beam=getattr(self, "mode", None) == "night", **kw)
        if m["kind"] == "bus":
            return streetlife.bus_pass(name, g, g + off, dwell=m["dwell"], **kw)
        d = off * (1.0 / max(off.length(), 1.0))
        start = g + d * 1150.0                           # one 23 m car, its middle on the old box's
        return streetlife.train(name, start, start + off, dwell=m["dwell"], cars=1, nose=False, **kw)

    FAN = "/Game/PolyHaven/Models/ceiling_fan/ceiling_fan/StaticMeshes/ceiling_fan"
    # each motion kind's own sound (design/gdd/audio.md Rule 1: a practical sound with its source in frame): asset, cm
    # it carries. A passing vehicle's pauses while it is round the corner (AAmbientMotion Pass).
    PRACTICAL = {"fan": ("amb_fan", 450), "flicker": ("amb_tube", 350), "car": ("amb_car", 1800),
                 "bus": ("amb_bus", 2600), "train": ("amb_train", 5000)}
    REACH = {"amb_tv": 700, "amb_fire": 450, "amb_getai": 4500}  # a motion's own `sound`, how far it carries

    def touch(self, a, name, t):
        """What using it sounds like (touch_sound): its own sound, silence, or the soft touch."""
        snd = touch_sound(name, t)
        if snd == "":
            a.set_editor_property("silent", True)
        elif snd and unreal.EditorAssetLibrary.does_asset_exist(f"/Game/Audio/{snd}"):
            a.set_editor_property("use_sound", unreal.load_asset(f"/Game/Audio/{snd}"))

    def emitter(self, name, at, asset, radius, follow=None):
        """A sound heard from `at` (spatialized, gone by `radius` cm), riding on `follow` if given. None while
        /Game/Audio/<asset> is not imported."""
        if not asset or not unreal.EditorAssetLibrary.does_asset_exist(f"/Game/Audio/{asset}"):
            return None
        s = self.actors.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(*at), unreal.Rotator())
        ac = s.get_component_by_class(unreal.AudioComponent)
        ac.set_sound(unreal.load_asset(f"/Game/Audio/{asset}"))
        att = unreal.SoundAttenuationSettings()
        att.set_editor_property("attenuation_shape_extents", unreal.Vector(radius * 0.1, 0, 0))  # full volume this close
        att.set_editor_property("falloff_distance", radius)
        ac.set_editor_property("override_attenuation", True)
        ac.set_editor_property("attenuation_overrides", att)
        if follow:
            s.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            k = unreal.AttachmentRule.KEEP_WORLD
            s.attach_to_actor(follow, "", k, k, k, False)
        return self.place(s, f"{name}_Sound", "Life")

    def fan(self, name, m):
        """A ceiling fan (Poly Haven): the body fixed, its blades turning (AmbientMotion ROTATE), `size[0]` across the
        blades, hung from 35 cm above `at` (the old blade box sat 35 cm under the ceiling). None if the model is missing."""
        body, blades = (unreal.load_asset(self.FAN + k) for k in ("", "_blades"))
        if not (isinstance(body, unreal.StaticMesh) and isinstance(blades, unreal.StaticMesh)):
            return None
        bb = blades.get_bounding_box()
        span = (m["size"] or (120,))[0]
        s = span / max(bb.max.x - bb.min.x, bb.max.y - bb.min.y, 1.0)
        top = max(body.get_bounding_box().max.z, bb.max.z)
        x, y, z = m["at"]
        at = unreal.Vector(x - (bb.min.x + bb.max.x) / 2 * s, y - (bb.min.y + bb.max.y) / 2 * s, z + 35 - top * s)
        b = self.actors.spawn_actor_from_class(unreal.StaticMeshActor, at, unreal.Rotator())
        b.static_mesh_component.set_static_mesh(body)
        b.set_actor_scale3d(unreal.Vector(s, s, s))
        self.place(b, f"{name}_Body", "Life")
        a = self.actors.spawn_actor_from_class(unreal.AmbientMotion, at, unreal.Rotator(yaw=self.rng_yaw(name)))
        a.set_editor_property("mode", unreal.AmbientMotionKind.ROTATE)
        a.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(blades)
        a.set_actor_scale3d(unreal.Vector(s, s, s))
        a.set_editor_property("rate", float(m["rate"] or 220) * (1 if span < 200 else 0.5))
        a.set_editor_property("phase", float(m["phase"]))
        return self.place(a, name, "Life")

    # a swaying thing's model by the word in its name (tools/blender life.py, hanging.py, smalls.py) and the slot its colour tints
    SWAYS = (("Laundry", "shirt_hung", "Cloth"), ("Towel", "towel_hung", "Cloth"), ("Banner", "banner", "Cloth"),
             ("Chime", "wind_chime", None), ("Beads", "bead_strand", None), ("Strap", "hand_strap", None),
             ("Curtain", "curtain", None), ("Sheer", "curtain", None))

    DOOR = "/Game/Custom/Models/lsw_door"   # tools/blender/office.py

    def motion_model(self, a, name, m, size, mat):
        """The motion's model riding on `a` (its own mesh left empty): a shirt or a banner hung from the top of the old box,
        which `a` moves to and sways from; a myna or a pigeon standing where the old ball sat, its feet on the ground;
        a street lamp's head. False while the model is not imported: the old primitive stays."""
        if m["kind"] not in ("bird", "sway", "streetlamp"):    # a flicker or a fan has no model (and no size)
            return False
        x, y, z = m["at"]
        if m["kind"] == "bird":
            kind = "myna" if "Myna" in name or sum(map(ord, name)) % 2 else "pigeon"
            k = size[0] / 18.0
            w, d, h = (v * k for v in ((26, 10, 20) if kind == "myna" else (30, 12, 24)))
            pivot, lo, hi, yaw, tint = (x, y, z - size[2] / 2), None, None, m["yaw"], ""
        else:
            kind, slot = ("lamp_head", None) if m["kind"] == "streetlamp" else \
                next(((kd, sl) for word, kd, sl in self.SWAYS if word in name), (None, None))
            w, d, h = (size[1], size[0], size[2]) if round(m["yaw"] / 90) % 2 else size
            yaw = 0 if w >= d else 90                 # its long side along the box's; it sways across it (AmbientMotion roll)
            w, d = (w, d) if w >= d else (d, w)
            pivot = (x, y, z) if m["kind"] == "streetlamp" else (x, y, z + h / 2)
            tint = f"#{slot}={mat}" if slot and m["mat"] else ""
        path = f"/Game/Custom/Models/lsw_{kind}"
        if not kind or not unreal.EditorAssetLibrary.list_assets(path, recursive=True, include_folder=False):
            return False
        ex, ey = (d, w) if round(yaw / 90) % 2 else (w, d)
        z0 = pivot[2] - (h if m["kind"] == "sway" else 0 if m["kind"] == "bird" else h / 2)
        part = self.mesh(f"{name}_Model", (x - ex / 2, y - ey / 2, z0), (x + ex / 2, y + ey / 2, z0 + h), "Life", f"{path}/@{yaw}!{tint}")
        part.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        part.static_mesh_component.set_collision_profile_name("NoCollision")
        a.set_actor_location_and_rotation(unreal.Vector(*pivot), unreal.Rotator(yaw=yaw), False, True)
        k = unreal.AttachmentRule.KEEP_WORLD
        part.attach_to_actor(a, "", k, k, k, False)
        return True

    @staticmethod
    def rng_yaw(name):
        return float(sum(map(ord, name)) % 360)  # fans in a row don't all stand at the same angle

    def bird(self, a, m, size, mat):
        """A myna or pigeon on the ground: the motion's sphere is the body; a head, a yellow beak and a cocked tail ride
        on it, so it hops and pecks as one (AmbientMotion PECK pitches the whole bird)."""
        import math
        k = size[0] / 18.0
        x, y, z = m["at"]
        r = math.radians(m["yaw"])
        fwd = lambda f, u: unreal.Vector(x + f * k * math.cos(r), y + f * k * math.sin(r), z + u * k)
        sphere, cone = (unreal.load_asset(f"/Engine/BasicShapes/{n}") for n in ("Sphere", "Cone"))
        for label, mesh, at, scale, rot, colour in (
                ("Head", sphere, fwd(9, 5), (7, 6.5, 7), unreal.Rotator(yaw=m["yaw"]), mat),
                ("Beak", cone, fwd(13.5, 4.5), (2.2, 2.2, 4), unreal.Rotator(pitch=-90, yaw=m["yaw"]), "yellow"),
                ("Tail", self.cube, fwd(-11, 3), (10, 5, 1.2), unreal.Rotator(pitch=20, yaw=m["yaw"]), mat)):
            p = self.actors.spawn_actor_from_class(unreal.StaticMeshActor, at, rot)
            p.static_mesh_component.set_static_mesh(mesh)
            p.static_mesh_component.set_material(0, self.mat(colour))
            p.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            p.set_actor_scale3d(unreal.Vector(*scale) * (0.01 * k))
            p.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            p.attach_to_actor(a, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            self.place(p, f"{a.get_actor_label()}_{label}", "Life")

    def sun(self, mode):
        """(kelvin, lux, pitch) of the sun or the moon. Exposure is fixed (no eye adaptation), so the moon stays low: at
        10 lux a lit wall at 22:00 read as afternoon. Outdoors the lamps carry the night; seen only through a window
        from a lit room, the moon is dimmer still."""
        if getattr(self.ch, "sun_at", None):
            return self.ch.sun_at
        if mode == "night":
            return 9000, 3.0 if self.ch.sky_mode else 1.5, -35
        return 5800, 4.0, -50

    def outlook(self):
        """What the set looks out on: (sky mode, the sides "NSEW" with a view out, the windows with a clear view, the
        bounds of all rooms and grounds). A window's view is clear when no other room or ground lies within 25 m
        outside it; such a window is left open on the city. With no sky of its own, the chapter takes its clear
        windows' time of day."""
        ch = self.ch
        areas = {**ch.rooms, **ch.grounds}
        if not areas:
            return None, "", [], None
        X0, Y0 = min(a["x0"] for a in areas.values()), min(a["y0"] for a in areas.values())
        X1, Y1 = max(a["x1"] for a in areas.values()), max(a["y1"] for a in areas.values())
        clear = []
        for w in ch.windows:
            r, a, b, D = ch.rooms[w["room"]], w["a"], w["b"], 2500
            sx0, sy0, sx1, sy1 = {"N": (a, r["y1"] + 15, b, r["y1"] + D), "S": (a, r["y0"] - D, b, r["y0"] - 15),
                                  "E": (r["x1"] + 15, a, r["x1"] + D, b), "W": (r["x0"] - D, a, r["x0"] - 15, b)}[w["side"]]
            if w.get("open") or not any(o["x0"] < sx1 and sx0 < o["x1"] and o["y0"] < sy1 and sy0 < o["y1"] for n, o in areas.items() if n != w["room"]):
                clear.append(w)
        mode = ch.sky_mode or (clear[0]["time"] if clear else None)
        if mode not in ("day", "night"):
            return None, "", [], (X0, Y0, X1, Y1)
        clear = [w for w in clear if w["time"] == mode]
        faces = {w["side"] for w in clear}
        for g in ch.grounds.values():                     # open grounds at the edge of the set look out too
            faces |= {s for s, edge in (("N", g["y1"] >= Y1 - 400), ("S", g["y0"] <= Y0 + 400), ("E", g["x1"] >= X1 - 400),
                                         ("W", g["x0"] <= X0 + 400)) if edge}
        return mode, "".join(sorted(faces)), clear, (X0, Y0, X1, Y1)

    def window_frame(self, w, r, folder=None):
        """An open window's aluminium frame: jambs, head, sill and a middle mullion, in the wall's thickness."""
        if r["place"] in self.NO_FITTINGS:   # a vehicle: its model frames the glass (Ch03: a sash window's mullion split the windscreen)
            return
        s, a, b, z0, z1, f = w["side"], w["a"], w["b"], w["z0"], w["z1"], folder or f"Sets/{w['room']}"
        o0, o1 = {"N": (r["y1"], r["y1"] + 10), "S": (r["y0"] - 10, r["y0"]), "E": (r["x1"], r["x1"] + 10), "W": (r["x0"] - 10, r["x0"])}[s]
        m = (a + b) / 2
        for n, (u0, u1, v0, v1) in enumerate(((a, a + 5, z0, z1), (b - 5, b, z0, z1), (a, b, z1 - 5, z1), (a, b, z0, z0 + 4),
                                              (m - 3, m + 3, z0, z1))):
            lo, hi = ((u0, o0, v0), (u1, o1, v1)) if s in "NS" else ((o0, u0, v0), (o1, u1, v1))
            self.box(f"{w['room']}_Frame{s}{a}_{n}", lo, hi, "metal", f)

    def city(self, folder, mode, faces, bounds):
        """The living city around the set (streetlife.city): roads with traffic, an MRT line, park connectors, the sky,
        and a few passers-by from the shared faces."""
        ch = self.ch
        if not getattr(ch, "city_on", True):
            return
        import random
        import streetlife
        rng = random.Random(ch.map + ":city")
        pool = [w for k in ("manny", "quinn") for w in PASSERS[k]]
        rng.shuffle(pool)
        before = set(self.actors.get_all_level_actors())
        streetlife.city(bounds, mode, folder, self.mat, haze=getattr(ch, "haze", 1.0), faces=faces,
                        walkers=[cast_class(w) for w in pool[:3]], seed=ch.map)
        print(f"CITY {ch.map}: {mode}, faces {faces or '-'}, {len(set(self.actors.get_all_level_actors()) - before)} actors")

    def skyline(self, folder, mode=None):
        """The estate around the set, by night or day. HDB slab blocks 50-80 m out on every side, a corridor tube line on
        each floor and a few homes still lit, under the haze of the sky (fog that starts past the set and fills
        the background). Stands in for a Fab city kit."""
        import random
        ch = self.ch
        rng = random.Random(ch.map)
        night = (mode or ch.sky_mode) == "night"
        areas = [(r["x0"], r["y0"], r["x1"], r["y1"]) for r in ch.rooms.values()] + \
                [(g["x0"], g["y0"], g["x1"], g["y1"]) for g in ch.grounds.values()]
        if not areas:
            return
        X0, Y0 = min(a[0] for a in areas), min(a[1] for a in areas)
        X1, Y1 = max(a[2] for a in areas), max(a[3] for a in areas)
        n = 0
        for side in "NSEW":
            a0, a1 = ((X0 - 6000, X1 + 6000) if side in "NS" else (Y0, Y1))
            t = a0 + rng.uniform(0, 2000)
            while t < a1:
                length, depth, out = rng.uniform(3500, 6000), 1300, rng.uniform(5000, 8000)
                floors = rng.randint(10, 20)
                face = {"N": Y1 + out, "S": Y0 - out, "E": X1 + out, "W": X0 - out}[side]
                back = face + (depth if side in "NE" else -depth)
                toward = -1 if side in "NE" else 1             # from the face toward the set

                def slab(u0, u1, w0, w1, z0, z1, mat, label):
                    lo, hi = (u0, min(w0, w1), z0), (u1, max(w0, w1), z1)
                    if side in "EW":
                        lo, hi = (min(w0, w1), u0, z0), (max(w0, w1), u1, z1)
                    self.box(label, lo, hi, mat, folder)

                n += 1
                slab(t, t + length, face, back, 0, floors * 280 + 150, "concrete", f"Block{n}")
                for f in range(1, floors + 1):
                    z = f * 280
                    slab(t + 150, t + length - 150, face, face + toward * 15, z - 40, z - 32, "corridor" if night else "asphalt", f"Block{n}_Floor{f}")
                    for _ in range(rng.choice((0, 0, 1, 1, 2)) if night else 0):
                        u = rng.uniform(t + 300, t + length - 420)
                        slab(u, u + 120, face, face + toward * 8, z - 230, z - 110, "homelit", f"Block{n}_Home{f}_{int(u)}")
                t += length + rng.uniform(1500, 4000)
        self.box("Estate", (X0 - 10000, Y0 - 10000, -30), (X1 + 10000, Y1 + 10000, -20), "asphalt", folder)  # ground out to the blocks
        fog = self.actors.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector((X0 + X1) / 2, (Y0 + Y1) / 2, 0), unreal.Rotator())
        c = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
        c.set_editor_property("fog_density", 0.05)
        c.set_editor_property("fog_height_falloff", 0.5)   # thins with height: the sky darkens overhead
        c.set_editor_property("start_distance", 2500.0)
        c.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(*(v * getattr(ch, "haze", 1.0) for v in (NIGHT_HAZE if night else DAY_HAZE)), 1))
        self.place(fog, "NightHaze" if night else "DayHaze", folder)

    def extras(self, folder):
        ch, made = self.ch, self.made
        mode, faces, clear, bounds = self.outlook()
        self.mode = mode
        if mode:
            if not any(isinstance(a, unreal.DirectionalLight) for a in self.actors.get_all_level_actors()):
                self.light(unreal.DirectionalLight, "Sky", (0, 0, 1000), (self.sun(mode)[2], 40, 0), folder, *self.sun(mode)[:2])
            self.skyline(folder, mode)
            self.city(f"{folder}/City", mode, faces, bounds)
            for w in clear:                       # the window a hand-built wall was opened for (dress_handbuilt.cut_window)
                self.window_frame(w, ch.rooms[w["room"]], f"{folder}/Windows")
        for name, p in ch.props.items():
            made[name] = self.prop(name, p, folder)
        for n, l in enumerate(ch.lights):
            a = self.light(unreal.PointLight, l["name"] or f"{folder}Lamp{n}", l["at"], (0, 0, 0), folder, l["kelvin"], l["intensity"], l["radius"])
            a.get_component_by_class(unreal.LightComponent).set_editor_property("specular_scale", l.get("specular", 1.0))
            if l["name"]:
                made[l["name"]] = a
        for name, t in ch.things.items():
            a = self.actors.spawn_actor_from_class(unreal.Interactable, unreal.Vector(*t["at"]), unreal.Rotator())
            self.look(a, name, t)
            a.set_editor_property("verb", unreal.Text(t["verb"]))
            a.set_editor_property("prompt_offset", unreal.Vector(0, 0, t["prompt_z"]))
            if t.get("examine"):
                a.set_editor_property("examine_line", unreal.Text(t["examine"]))
            a.set_editor_property("repeatable", bool(t.get("repeatable")))
            self.touch(a, name, t)
            made[name] = self.place(a, name, folder)
        for name, t in ch.things.items():
            if t.get("toggle"):
                made[name].set_editor_property("toggle_on_use", [made[n] for n in t["toggle"]])
        self.life()
        for a in self.actors.get_all_level_actors():  # life lands in "Life"/"Doors": move it under the folder
            if str(a.get_folder_path()) in ("Life", "Doors"):
                a.set_folder_path(f"{folder}/{a.get_folder_path()}")

    def life(self):
        """Doors, people walking, fans, buses, trains, birds, flickering lights (AmbientLife.h)."""
        ch, made = self.ch, self.made
        import math
        for name, d in ch.doors.items():
            hx, hy = d["hinge"]
            hinge = self.actors.spawn_actor_from_class(unreal.Interactable, unreal.Vector(hx, hy, 0), unreal.Rotator(yaw=d["yaw"]))
            hinge.set_editor_property("verb", unreal.Text(d["verb"]))
            hinge.set_editor_property("repeatable", True)
            hinge.set_editor_property("enabled", d["enabled"])
            hinge.set_editor_property("used_rotation", unreal.Rotator(yaw=d["swing"]))
            hinge.set_editor_property("effect_time", 0.8)
            self.touch(hinge, name, {"verb": d["verb"], "sound": "sfx_door"})
            ux, uy = math.cos(math.radians(d["yaw"])), math.sin(math.radians(d["yaw"]))
            hinge.set_editor_property("prompt_offset", unreal.Vector(ux * d["width"] / 2, uy * d["width"] / 2, 110))
            if unreal.EditorAssetLibrary.does_directory_exist(self.DOOR):   # the modelled leaf, its levers both sides
                slab = self.mesh(f"{name}_Slab", (hx, hy - 9, 0), (hx + d["width"], hy + 9, d["height"]), "Doors", f"{self.DOOR}/@0!#Leaf={d['mat']}")
                slab.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
                at = slab.get_actor_location()                              # built along +X from the hinge: turn it to yaw
                dx, dy = at.x - hx, at.y - hy
                slab.set_actor_location(unreal.Vector(hx + dx * ux - dy * uy, hy + dx * uy + dy * ux, at.z), False, True)
            else:
                slab = self.box(f"{name}_Slab", (hx, hy - 2, 0), (hx + d["width"], hy + 2, d["height"]), d["mat"], "Doors")
                slab.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
                slab.set_actor_location(unreal.Vector(hx + ux * d["width"] / 2, hy + uy * d["width"] / 2, d["height"] / 2), False, True)
            slab.set_actor_rotation(unreal.Rotator(yaw=d["yaw"]), True)
            slab.attach_to_actor(hinge, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            if d["open"]:
                hinge.set_actor_rotation(unreal.Rotator(yaw=d["yaw"] + d["swing"]), True)
                hinge.set_editor_property("used_rotation", unreal.Rotator(yaw=-d["swing"]))
                hinge.set_editor_property("verb", unreal.Text("Close the door"))
            made[name] = self.place(hinge, name, "Doors")
        turn = {"manny": 0, "quinn": 0}
        for name, w in ch.walkers.items():
            if "_Walker" in name and near_camera(w["points"], ch.cameras.values()):
                print(f"WALKER {name} skipped: its route walks through a camera")   # a stranger's face filling Maya's line
                continue
            x, y = w["points"][0][:2]
            a = self.actors.spawn_actor_from_class(unreal.AmbientWalker, unreal.Vector(x, y, 0), unreal.Rotator())
            a.set_editor_property("points", [unreal.Vector(p[0], p[1], 0) for p in w["points"]])
            a.set_editor_property("speed", float(w["speed"]))
            a.set_editor_property("pause", float(w["pause"]))
            if "_Walker" in name:  # a set's passer-by ("Front_Walker32", sets_common): the shared faces in turn
                pool = PASSERS[w["body"]]
                who = pool[turn[w["body"]] % len(pool)]
                turn[w["body"]] += 1
            else:
                who = cast_of(name, ch.map)
            a.set_editor_property("meta_human_class", cast_class(who))
            made[name] = self.place(a, name, "Life")
        presets = {  # kind: (mode, mesh, size cm, material, rate)
            "fan": ("ROTATE", "box", (120, 12, 2), "white", 220), "bus": ("PASS", "box", (1200, 255, 300), "green", None),
            "car": ("PASS", "box", (450, 180, 145), "dark", None), "train": ("PASS", "box", (2300, 320, 360), "metal", None),
            "bird": ("PECK", "sphere", (18, 9, 10), "dark", 14), "flicker": ("FLICKER", None, None, None, 40),
            "sway": ("SWAY", "box", (60, 2, 80), "fabric", 10), "streetlamp": ("PASS", "sphere", (40, 40, 14), "sodium", None)}
        sphere = unreal.load_asset("/Engine/BasicShapes/Sphere")
        for name, m in ch.motions.items():
            if m["kind"] in ("car", "bus", "train"):
                made[name] = self.vehicle(name, m, presets[m["kind"]][2])
                continue
            if m["kind"] == "fan" and (f := self.fan(name, m)):
                made[name] = f
                continue
            mode, mesh, size, mat, rate = presets[m["kind"]]
            size, mat = m["size"] or size, m["mat"] or mat
            a = self.actors.spawn_actor_from_class(unreal.AmbientMotion, unreal.Vector(*m["at"]), unreal.Rotator(yaw=m["yaw"]))
            a.set_editor_property("mode", getattr(unreal.AmbientMotionKind, mode))
            modelled = self.motion_model(a, name, m, size, mat)
            if mesh and not modelled:
                sm = a.get_component_by_class(unreal.StaticMeshComponent)
                sm.set_static_mesh(sphere if mesh == "sphere" else self.cube)
                sm.set_material(0, self.mat(mat))
                a.set_actor_scale3d(unreal.Vector(*size) * 0.01)
            a.set_editor_property("rate", float(m["rate"] or rate or 0))
            a.set_editor_property("offset", unreal.Vector(*m["offset"]))
            a.set_editor_property("period", float(m["period"]))
            a.set_editor_property("gap", float(m["gap"]))
            a.set_editor_property("dwell", float(m["dwell"]))
            a.set_editor_property("phase", float(m["phase"]))
            if m["light"]:
                a.set_editor_property("light", made[m["light"]])
            if m["kind"] == "bird" and not modelled:
                self.bird(a, m, size, mat)
            if m["kind"] == "streetlamp":
                l = self.light(unreal.PointLight, f"{name}_Light", (m["at"][0], m["at"][1], m["at"][2] - 20), (0, 0, 0), "Life", 2000, 300.0, 1600)
                l.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
                l.get_component_by_class(unreal.LightComponent).set_editor_property("cast_shadows", False)
                l.attach_to_actor(a, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            if m["kind"] in ("bus", "train"):  # a lit band of windows
                w = self.box(f"{name}_Windows", (0, 0, 0), (1, 1, 1), "lamp", "Life")
                w.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
                w.set_actor_scale3d(unreal.Vector(size[0] * 0.009, size[1] * 0.0102, size[2] * 0.0025))
                w.set_actor_location(unreal.Vector(m["at"][0], m["at"][1], m["at"][2] + size[2] * 0.18), False, True)
                w.attach_to_actor(a, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            made[name] = self.place(a, name, "Life")
        for name, m in ch.motions.items():
            asset, radius = self.PRACTICAL.get(m["kind"], (None, 0))
            asset = asset if m["sound"] is None else m["sound"]
            radius = self.REACH.get(asset, radius)
            if made.get(name) and asset:
                rides = m["kind"] in ("car", "bus", "train")
                v = made[name].get_actor_location()
                self.emitter(name, (v.x, v.y, v.z + 80) if rides else m["at"], asset, radius or 600, follow=made[name] if rides else None)

    def cond(self, c):
        s = unreal.StoryCondition()
        s.set_editor_property("key", c["key"])
        s.set_editor_property("value", c["value"])
        s.set_editor_property("negate", c["negate"])
        return s

    def eff(self, e):
        s = unreal.StoryEffect()
        if "key" in e:
            s.set_editor_property("key", e["key"])
            s.set_editor_property("value", e["value"])
        if "metric" in e:
            s.set_editor_property("metric", e["metric"])
            s.set_editor_property("delta", e["delta"])
        return s

    def line(self, l):
        s = unreal.StoryLine()
        s.set_editor_property("speaker", unreal.Text(l["speaker"]))
        s.set_editor_property("text", unreal.Text(l["text"]))
        s.set_editor_property("pause", float(l["pause"]))
        s.set_editor_property("requires", [self.cond(c) for c in l["requires"]])
        s.set_editor_property("show", [self.made[n] for n in l["show"]])
        s.set_editor_property("hide", [self.made[n] for n in l["hide"]])
        return s

    def option(self, o):
        s = unreal.StoryOption()
        s.set_editor_property("label", unreal.Text(o["label"]))
        s.set_editor_property("requires", [self.cond(c) for c in o["requires"]])
        s.set_editor_property("effects", [self.eff(e) for e in o["effects"]])
        if o["goto"]:
            s.set_editor_property("goto", o["goto"])
        s.set_editor_property("hold", o["hold"])
        s.set_editor_property("reply", unreal.Text(o["reply"]))
        return s

    def beat(self, b):
        s = unreal.StoryBeat()
        s.set_editor_property("kind", getattr(unreal.StoryBeatKind, re.sub(r"(?<!^)(?=[A-Z])", "_", b["kind"]).upper()))  # FixBands -> FIX_BANDS
        if b["label"]:
            s.set_editor_property("label", b["label"])
        s.set_editor_property("requires", [self.cond(c) for c in b["requires"]])
        if "text" in b:
            s.set_editor_property("text", unreal.Text(b["text"] or ""))
        if b.get("target"):
            s.set_editor_property("target", self.made[b["target"]])
        if "lines" in b:
            s.set_editor_property("lines", [self.line(l) for l in b["lines"]])
        if "options" in b:
            s.set_editor_property("options", [self.option(o) for o in b["options"]])
            s.set_editor_property("timer", b["timer"])
            s.set_editor_property("silence_option", b["silence"])
            s.set_editor_property("aegis", b["aegis"])
        if "typed" in b:
            s.set_editor_property("typed", b["typed"])
        if "effects" in b:
            s.set_editor_property("effects", [self.eff(e) for e in b["effects"]])
        if b.get("goto"):
            s.set_editor_property("goto", b["goto"])
        if b.get("camera"):
            s.set_editor_property("camera", self.made[b["camera"]])
        if b.get("teleport_to"):
            s.set_editor_property("teleport_to", self.made[b["teleport_to"]])
        s.set_editor_property("show", [self.made[n] for n in b.get("show", [])])
        s.set_editor_property("hide", [self.made[n] for n in b.get("hide", [])])
        if b.get("next_level"):
            s.set_editor_property("next_level", b["next_level"])
        return s


if __name__ == "__main__" and unreal is None:
    # python3 Scripts/chapter_kit.py --check Scripts/chapters/ch01.py [more files]
    files = [a for a in sys.argv[1:] if a != "--check"]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    failed = 0
    for f in files:
        try:
            code = compile(open(f).read(), f, "exec")
            exec(code, {"__file__": os.path.abspath(f), "__name__": "__chapter__"})
        except SystemExit as e:
            failed += 1
            print(e)
        except Exception as e:
            failed += 1
            print(f"{f}: {type(e).__name__}: {e}")
    sys.exit(1 if failed else 0)
