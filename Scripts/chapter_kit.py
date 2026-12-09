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
import os
import re
import sys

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
    "glass": ((0.03, 0.035, 0.04), 0.1, 0.5, None), "asphalt": ((0.035, 0.035, 0.04), 0.55, 0, None),
    "tile": ((0.42, 0.52, 0.47), 0.3, 0, None), "carpet": ((0.1, 0.11, 0.12), 0.95, 0, None),
    "floor": ((0.3, 0.22, 0.15), 0.6, 0, None), "skin": ((0.55, 0.4, 0.32), 0.6, 0, None),
    "screen": ((0, 0, 0), 0.2, 0, (0.25, 0.32, 0.3)), "lamp": ((0, 0, 0), 0.5, 0, (8, 6, 3)),
    "day": ((0, 0, 0), 0.5, 0, (2.2, 2.4, 2.6)), "night": ((0, 0, 0), 0.3, 0, (0.01, 0.018, 0.04)),
    "sodium": ((0, 0, 0), 0.5, 0, (12, 6, 1.5)), "alarm": ((0, 0, 0), 0.5, 0, (6, 0.2, 0.15)),
    # set dressers (sets_a.py)
    "orange": ((0.62, 0.24, 0.03), 0.6, 0, None), "marble": ((0.78, 0.77, 0.74), 0.25, 0, None),
    "gold": ((0.62, 0.45, 0.14), 0.3, 1, None), "yellow": ((0.62, 0.5, 0.05), 0.6, 0, None),
    "ledpink": ((0, 0, 0), 0.5, 0, (6, 0.4, 3)), "ledblue": ((0, 0, 0), 0.5, 0, (0.4, 1.2, 7)),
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
}

MATERIALS.update({  # sets_b.py (work and care places)
    "laminate": ((0.6, 0.6, 0.58), 0.45, 0, None), "teal": ((0.05, 0.22, 0.24), 0.7, 0, None),
    "orange": ((0.6, 0.18, 0.02), 0.6, 0, None), "yellow": ((0.62, 0.48, 0.05), 0.6, 0, None),
    "cardboard": ((0.42, 0.3, 0.18), 0.9, 0, None), "led": ((0, 0, 0), 0.5, 0, (0.3, 2.5, 0.6)),
})
MATERIALS.update({  # the night skyline: HDB common-corridor tubes and lit homes, seen from 50-80 m
    "corridor": ((0, 0, 0), 0.5, 0, (1.4, 1.6, 1.7)), "homelit": ((0, 0, 0), 0.5, 0, (1.6, 1.1, 0.55)),
})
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
    ("Ch02", "Receptionist"): "Lani", ("Ch02", "Neighbour1"): "Sunita", ("Ch02", "Neighbour2"): "Walter",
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


def spawn_cast(actors, who, label, loc, rot, anim):
    """A cast MetaHuman standing in the level, looping `anim` on its body (offset by label so a crowd isn't in step).
    Nothing on it collides."""
    a = actors.spawn_actor_from_class(cast_class(who), loc, rot)
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        c.modify()
        c.set_collision_profile_name("NoCollision")
    body = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Body")
    a.modify()
    body.override_animation_data(anim, True, True, (sum(map(ord, label)) % 20) / 10.0, 1.0)
    return a


MUSIC = {"Julian": "mus_julian", "Vance": "mus_vance", "Rhea": "mus_rhea"}
MUSIC_PIECES = set(MUSIC.values()) | {"mus_title", ""}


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

    # ---------------- sets ----------------
    def room(self, name, x0, y0, x1, y1, h=260, floor="floor", walls="paint", light="warm", ceiling=True):
        self._new(name)
        self.rooms[name] = dict(x0=x0, y0=y0, x1=x1, y1=y1, h=h, floor=floor, walls=walls, light=light, ceiling=ceiling)

    def ground(self, name, x0, y0, x1, y1, mat="concrete"):
        self._new(name)
        self.grounds[name] = dict(x0=x0, y0=y0, x1=x1, y1=y1, mat=mat)

    def sky(self, mode="night", haze=1.0):
        """haze scales the night sky's glow for a map with its own exposure (the Prologue is darker)."""
        self.sky_mode, self.haze = mode, haze

    def opening(self, room, side, a, b, top=210):
        self.openings.append(dict(room=room, side=side, a=a, b=b, top=top))

    def window(self, room, side, a, b, time="day", z0=90, z1=210):
        self.windows.append(dict(room=room, side=side, a=a, b=b, time=time, z0=z0, z1=z1))

    def prop(self, name, lo, hi, mat="wood", shape="box"):
        self._new(name)
        self.props[name] = dict(lo=lo, hi=hi, mat=mat, shape=shape)

    def lamp(self, at, kelvin=3000, intensity=8.0, radius=600, name=None):
        if name:
            self._new(name)
        self.lights.append(dict(at=at, kelvin=kelvin, intensity=intensity, radius=radius, name=name))

    # ---------------- life and interaction ----------------
    def walker(self, name, points, body="manny", speed=95.0, pause=3.0):
        """Someone going about their day along a loop of floor points (x, y)."""
        self._new(name)
        if len(points) < 2:
            raise ValueError(f"walker {name}: give at least two points")
        self.walkers[name] = dict(points=points, body=body, speed=speed, pause=pause)

    def motion(self, name, kind, at, yaw=0, offset=(3000, 0, 0), period=8.0, gap=12.0, dwell=0.0, rate=None,
               size=None, mat=None, light=None, phase=0.0):
        """kind: fan | bus | car | train | bird | flicker | sway (see AAmbientMotion)."""
        self._new(name)
        if kind not in ("fan", "bus", "car", "train", "bird", "flicker", "sway"):
            raise ValueError(f"motion {name}: kind {kind!r}")
        if kind == "flicker" and not light:
            raise ValueError(f"motion {name}: flicker needs light=<a named lamp>")
        self.motions[name] = dict(kind=kind, at=at, yaw=yaw, offset=offset, period=period, gap=gap, dwell=dwell,
                                  rate=rate, size=size, mat=mat, light=light, phase=phase)

    def examine(self, name, at, line, verb="Look", size=(20, 20, 20), mat="paper", shape="box", prompt_z=20):
        """Something she can look at, any time: a short aside (<= 90 characters, her eye, not a narrator)."""
        if len(line) > 90:
            raise ValueError(f"examine {name}: keep the line under 90 characters")
        self.thing(name, at, verb, size=size, mat=mat, shape=shape, prompt_z=prompt_z)
        self.things[name].update(examine=line, repeatable=True)

    def door(self, name, hinge, width=90, height=205, yaw=0, swing=90, open=False, mat="wood", verb="Open the door"):
        """A door hinged at (x, y); closed it runs along yaw from the hinge. open=True starts it open."""
        self._new(name)
        self.doors[name] = dict(hinge=hinge, width=width, height=height, yaw=yaw, swing=swing, open=open, mat=mat, verb=verb)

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


    def person(self, name, at, yaw=0, hidden=False, body="manny"):
        self._new(name)
        self.people[name] = dict(at=at, yaw=yaw, hidden=hidden, body=body)

    def thing(self, name, at, verb, size=(20, 20, 20), mat="paper", shape="box", hold=0.0, enabled=True,
              hidden=False, radius=0.0, prompt_z=20, fact_key="", sound=None):
        self._new(name)
        self.things[name] = dict(at=at, verb=verb, size=size, mat=mat, shape=shape, hold=hold, enabled=enabled,
                                 hidden=hidden, radius=radius, prompt_z=prompt_z, fact=fact_key, sound=sound)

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
            set(self.walkers) | set(self.motions) | set(self.doors) | {l["name"] for l in self.lights if l["name"]}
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
            if b["kind"] == "Use" and b["target"] not in self.things:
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
    def build(self):
        errors = self.check()
        if errors:
            raise SystemExit(f"{self.map}: {len(errors)} problem(s):\n  " + "\n  ".join(errors))
        if unreal is None:
            print(f"OK {self.map}: {len(self.rooms)} rooms, {len(self.things)} things, {len(self.people)} people, {len(self.beats)} beats")
            return
        _Builder(self).run()


class _Builder:
    def __init__(self, ch):
        self.ch = ch
        self.actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.eal = unreal.EditorAssetLibrary
        self.cube = unreal.load_asset("/Engine/BasicShapes/Cube")
        self.cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder")
        self.made = {}
        self.mats = {}

    def mat(self, name):
        if name in self.mats:
            return self.mats[name]
        path = f"/Game/Chapters/Materials/MI_{name}"
        if self.eal.does_asset_exist(path):
            mi = unreal.load_asset(path)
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

    def place(self, a, label, folder):
        a.set_actor_label(label)
        a.set_folder_path(folder)
        return a

    def box(self, label, lo, hi, mat, folder, shape="box"):
        if shape.startswith("/"):
            return self.mesh(label, lo, hi, folder, shape)
        lo, hi = unreal.Vector(*lo), unreal.Vector(*hi)
        a = self.actors.spawn_actor_from_class(unreal.StaticMeshActor, (lo + hi) * 0.5, unreal.Rotator())
        a.static_mesh_component.set_static_mesh(self.cyl if shape == "cylinder" else self.cube)
        a.set_actor_scale3d((hi - lo) * 0.01)
        a.static_mesh_component.set_material(0, self.mat(mat))
        return self.place(a, label, folder)

    def mesh(self, label, lo, hi, folder, shape):
        """A model (Fab) in place of a box: shape "/Game/Path/Mesh@yaw". Scaled uniformly to fit inside lo..hi, centred,
        standing on the floor of the box, turned by yaw. It keeps its own materials."""
        import math
        path, _, yaw = shape.partition("@")
        yaw = float(yaw or 0)
        m = unreal.load_asset(path)
        if not isinstance(m, unreal.StaticMesh):  # a missing or non-model asset: the plain box, never a failed build
            unreal.log_warning(f"chapter_kit: {path} is not a static mesh; {label} stays a box")
            return self.box(label, lo, hi, "metal", folder)
        bb = m.get_bounding_box()
        mn, mx = bb.min, bb.max
        w, d, h = mx.x - mn.x, mx.y - mn.y, mx.z - mn.z
        if int(round(yaw / 90)) % 2:
            w, d = d, w
        s = min((hi[0] - lo[0]) / max(w, 1e-3), (hi[1] - lo[1]) / max(d, 1e-3), (hi[2] - lo[2]) / max(h, 1e-3))
        cx, cy = (mn.x + mx.x) / 2 * s, (mn.y + mx.y) / 2 * s
        r = math.radians(yaw)
        ox, oy = cx * math.cos(r) - cy * math.sin(r), cx * math.sin(r) + cy * math.cos(r)
        at = unreal.Vector((lo[0] + hi[0]) / 2 - ox, (lo[1] + hi[1]) / 2 - oy, lo[2] - mn.z * s)
        a = self.actors.spawn_actor_from_class(unreal.StaticMeshActor, at, unreal.Rotator(yaw=yaw))
        a.static_mesh_component.set_static_mesh(m)
        a.set_actor_scale3d(unreal.Vector(s, s, s))
        return self.place(a, label, folder)

    def light(self, cls, label, loc, rot, folder, kelvin, intensity, radius=None):
        a = self.actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=0))
        c = a.get_component_by_class(unreal.LightComponent)
        c.set_editor_property("intensity", intensity)
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", kelvin)
        if radius:
            c.set_editor_property("attenuation_radius", radius)
        return self.place(a, label, folder)

    def wall(self, name, side, r, mat):
        """A wall with this room's openings and windows cut out of it."""
        x0, y0, x1, y1, h, t = r["x0"], r["y0"], r["x1"], r["y1"], r["h"], 10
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

        cursor, i = along[0] - (t if side in "NS" else 0), 0
        for a, b, z0, z1 in cuts:
            seg(cursor, a, 0, h, i); i += 1
            seg(a, b, 0, z0, i); i += 1          # under a window
            seg(a, b, z1, h, i); i += 1          # over a door or window
            cursor = b
        seg(cursor, along[1] + (t if side in "NS" else 0), 0, h, i)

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
            self.box(f"{name}_Floor", (r["x0"] - 10, r["y0"] - 10, -10), (r["x1"] + 10, r["y1"] + 10, 0), r["floor"], f"Sets/{name}")
            if r["ceiling"]:
                self.box(f"{name}_Ceiling", (r["x0"] - 10, r["y0"] - 10, r["h"]), (r["x1"] + 10, r["y1"] + 10, r["h"] + 10), "white", f"Sets/{name}")
            for side in "NSEW":
                self.wall(name, side, r, r["walls"])
            if LIGHTS.get(r["light"]):
                k, i = LIGHTS[r["light"]]
                self.light(unreal.PointLight, f"{name}_Light", ((r["x0"] + r["x1"]) / 2, (r["y0"] + r["y1"]) / 2, r["h"] - 20), (0, 0, 0),
                           f"Sets/{name}", k, i, max(r["x1"] - r["x0"], r["y1"] - r["y0"]) * 1.4)
        for w in ch.windows:
            r = ch.rooms[w["room"]]
            s, a, b = w["side"], w["a"], w["b"]
            glass = {"S": ((a, r["y0"] - 4, w["z0"]), (b, r["y0"] - 2, w["z1"])), "N": ((a, r["y1"] + 2, w["z0"]), (b, r["y1"] + 4, w["z1"])),
                     "W": ((r["x0"] - 4, a, w["z0"]), (r["x0"] - 2, b, w["z1"])), "E": ((r["x1"] + 2, a, w["z0"]), (r["x1"] + 4, b, w["z1"]))}[s]
            self.box(f"{w['room']}_Window{s}{a}", glass[0], glass[1], w["time"], f"Sets/{w['room']}")
            if w["time"] == "day":
                mid = ((glass[0][0] + glass[1][0]) / 2, (glass[0][1] + glass[1][1]) / 2, (w["z0"] + w["z1"]) / 2)
                yaw = {"S": 90, "N": -90, "W": 0, "E": 180}[s]
                self.light(unreal.RectLight, f"{w['room']}_Daylight{s}{a}", mid, (0, yaw, 0), f"Sets/{w['room']}", 6000, 20.0)
        for name, g in ch.grounds.items():
            self.box(name, (g["x0"], g["y0"], -10), (g["x1"], g["y1"], 0), g["mat"], f"Sets/{name}")
        if ch.sky_mode:
            k, i, pitch = (8000, 0.15, -35) if ch.sky_mode == "night" else (5800, 4.0, -50)
            self.light(unreal.DirectionalLight, "Sky", (0, 0, 1000), (pitch, 40, 0), "Sets", k, i)
        if ch.sky_mode:
            self.skyline("Sets/Skyline")
        for n, l in enumerate(ch.lights):
            a = self.light(unreal.PointLight, l["name"] or f"Lamp{n}", l["at"], (0, 0, 0), "Sets", l["kelvin"], l["intensity"], l["radius"])
            if l["name"]:
                made[l["name"]] = a
        for name, p in ch.props.items():
            made[name] = self.box(name, p["lo"], p["hi"], p["mat"], "Props", p["shape"])
        idle = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
        for name, p in ch.people.items():
            x, y = p["at"][:2]
            a = spawn_cast(self.actors, cast_of(name, ch.map), name, unreal.Vector(x, y, 0), unreal.Rotator(yaw=p["yaw"] - 90), idle)
            if p["hidden"]:
                a.set_actor_hidden_in_game(True)
            made[name] = self.place(a, name, "People")
        for name, t in ch.things.items():
            a = self.actors.spawn_actor_from_class(unreal.Interactable, unreal.Vector(*t["at"]), unreal.Rotator())
            m = a.get_component_by_class(unreal.StaticMeshComponent)
            if t["shape"]:
                m.set_static_mesh(self.cyl if t["shape"] == "cylinder" else self.cube)
                a.set_actor_scale3d(unreal.Vector(*t["size"]) * 0.01)
                m.set_material(0, self.mat(t["mat"]))
            a.set_editor_property("verb", unreal.Text(t["verb"]))
            a.set_editor_property("hold_time", float(t["hold"]))
            a.set_editor_property("enabled", t["enabled"])
            a.set_editor_property("fact", t["fact"])
            a.set_editor_property("prompt_offset", unreal.Vector(0, 0, t["prompt_z"]))
            a.set_editor_property("use_radius_override", float(t["radius"]))
            if t.get("sound"):
                a.set_editor_property("use_sound", unreal.load_asset(f"/Game/Audio/{t['sound']}"))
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
            cc.set_editor_property("current_aperture", 8.0)  # greybox: keep the room in focus
            fs = cc.get_editor_property("focus_settings")
            fs.set_editor_property("manual_focus_distance", (look - at).length())
            cc.set_editor_property("focus_settings", fs)
            made[name] = self.place(a, name, "Cameras")

        # the navmesh the self-play walks (built at runtime: RecastNavMesh RuntimeGeneration=Dynamic)
        areas = list(ch.rooms.values()) + list(ch.grounds.values())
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

    def skyline(self, folder):
        """The estate around the set, by night or day. HDB slab blocks 50-80 m out on every side, a corridor tube line on
        each floor and a few homes still lit, under the haze of the sky (fog that starts past the set and fills
        the background). Stands in for a Fab city kit."""
        import random
        ch = self.ch
        rng = random.Random(ch.map)
        night = ch.sky_mode == "night"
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
        if ch.sky_mode:
            self.skyline(folder)
        for name, p in ch.props.items():
            made[name] = self.box(name, p["lo"], p["hi"], p["mat"], folder, p["shape"])
        for n, l in enumerate(ch.lights):
            a = self.light(unreal.PointLight, l["name"] or f"{folder}Lamp{n}", l["at"], (0, 0, 0), folder, l["kelvin"], l["intensity"], l["radius"])
            if l["name"]:
                made[l["name"]] = a
        for name, t in ch.things.items():
            a = self.actors.spawn_actor_from_class(unreal.Interactable, unreal.Vector(*t["at"]), unreal.Rotator())
            m = a.get_component_by_class(unreal.StaticMeshComponent)
            if t["shape"]:
                m.set_static_mesh(self.cyl if t["shape"] == "cylinder" else self.cube)
                a.set_actor_scale3d(unreal.Vector(*t["size"]) * 0.01)
                m.set_material(0, self.mat(t["mat"]))
            a.set_editor_property("verb", unreal.Text(t["verb"]))
            a.set_editor_property("prompt_offset", unreal.Vector(0, 0, t["prompt_z"]))
            if t.get("examine"):
                a.set_editor_property("examine_line", unreal.Text(t["examine"]))
            a.set_editor_property("repeatable", bool(t.get("repeatable")))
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
            hinge.set_editor_property("used_rotation", unreal.Rotator(yaw=d["swing"]))
            hinge.set_editor_property("effect_time", 0.8)
            ux, uy = math.cos(math.radians(d["yaw"])), math.sin(math.radians(d["yaw"]))
            hinge.set_editor_property("prompt_offset", unreal.Vector(ux * d["width"] / 2, uy * d["width"] / 2, 110))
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
            "sway": ("SWAY", "box", (60, 2, 80), "fabric", 10)}
        sphere = unreal.load_asset("/Engine/BasicShapes/Sphere")
        for name, m in ch.motions.items():
            mode, mesh, size, mat, rate = presets[m["kind"]]
            size, mat = m["size"] or size, m["mat"] or mat
            a = self.actors.spawn_actor_from_class(unreal.AmbientMotion, unreal.Vector(*m["at"]), unreal.Rotator(yaw=m["yaw"]))
            a.set_editor_property("mode", getattr(unreal.AmbientMotionKind, mode))
            if mesh:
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
            if m["kind"] in ("bus", "train"):  # a lit band of windows
                w = self.box(f"{name}_Windows", (0, 0, 0), (1, 1, 1), "lamp", "Life")
                w.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
                w.set_actor_scale3d(unreal.Vector(size[0] * 0.009, size[1] * 0.0102, size[2] * 0.0025))
                w.set_actor_location(unreal.Vector(m["at"][0], m["at"][1], m["at"][2] + size[2] * 0.18), False, True)
                w.attach_to_actor(a, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            made[name] = self.place(a, name, "Life")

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
