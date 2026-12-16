# Chapter 16 · St Anne's (Act III, Julian then Vance, Days 18-21). Playable POV: Julian; Vance's side of the
# room (the biscuit tin) is a watched choice. Source: vault narrative/Act III - The Convergence.md (Julian 1-2,
# Vance 3); Canon.md; mechanics/Resonance Triggers.md (the phone log: no hazard marker, Delete after a plain Notice).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

LOG = "[phone log, 2046] term-end concert · 14 work messages sent"
KEEP = opt("Keep", effects=[metric("RS_Julian", 5), fact("state.PhoneLog", "Kept")])

ch = Chapter("Ch16", "Chapter 16 · St Anne's", pov="Julian", ambience="room")
ch.sky("day")

# Leo's flat (an HDB living room, 5 x 4.2 m)
ch.room("Flat", 0, 0, 500, 420, light="warm", place="leo_living")
ch.window("Flat", "W", 120, 320, time="day")
ch.prop("LeoPiano", (200, 330, 0), (400, 410, 128), "dark")  # the same upright as every other visit
ch.thing("Keys", (300, 320, 78), "Play", size=(60, 10, 2), mat="white")
ch.prop("Table", (330, 60, 0), (480, 180, 74), "wood")
ch.thing("Leaflet", (360, 120, 76), "Read the Farewell leaflet", size=(15, 22, 1))
ch.person("Leo", (100, 260), yaw=0)
ch.person("LeoAtKeys", (210, 290), yaw=45, hidden=True)
ch.camera("FlatCam", (470, 390, 170), look_at=(270, 330, 100))

# St Anne's, the lounge
ch.room("StAnnes", 900, 0, 1700, 600, light="warm", floor="floor", place="st_annes")
ch.window("StAnnes", "N", 1000, 1200, time="day")
ch.prop("Piano", (1300, 480, 0), (1500, 560, 128), "dark")
ch.thing("PianoKeys", (1400, 470, 78), "Play", size=(60, 10, 2), mat="white")
ch.prop("Armchair", (1260, 160, 0), (1340, 240, 45), "fabric")
ch.prop("Tin", (1340, 250, 45), (1360, 270, 55), "red", shape="cylinder")
ch.person("Agnes", (1300, 190), yaw=90, body="quinn", pose="sit")   # in her armchair (it faces N): she stood in it
ch.person("Vance", (1600, 300), yaw=180)
ch.point("StAnnesDoor", (1000, 150), yaw=40)
ch.camera("StAnnesCam", (1650, 560, 170), look_at=(1350, 300, 110))
ch.camera("VanceCam", (1100, 80, 160), look_at=(1550, 280, 140))

# The bench by the drop-off
ch.ground("DropOff", 800, -1300, 2400, 0, mat="asphalt", place="st_annes_dropoff")   # the home's drop-off and car park, 16 x 13 m
ch.prop("Bench", (1150, -450, 0), (1450, -400, 45), "wood")
ch.thing("Letter", (1300, -385, 50), "Hold out the letter", size=(20, 28, 2))
ch.thing("Key", (1360, -385, 50), "Give him the key", size=(8, 3, 2), mat="metal")
ch.person("VanceBench", (1200, -425), yaw=90, hidden=True, pose="sit")
ch.person("AgnesBench", (1480, -300), yaw=180, hidden=True, body="quinn")
ch.point("BenchPoint", (1300, -150), yaw=270)
ch.camera("BenchCam", (1600, -80, 160), look_at=(1260, -420, 90))
ch.lamp((1480, -220, 300), kelvin=5600, intensity=14.0, radius=800, name="BenchFill")   # sky bounce off the home's white wall: the 4-lux sun left Vance and Julian black against the trees

ch.player((150, 120), yaw=0)

# ---- things to look at; the places dressed ----
ch.examine("SheetMusic", (340, 404, 76), "Leo's sheet music. Bar eleven circled in pencil, twice.",
           size=(30, 4, 25))
ch.examine("ACPLeaflet", (903, 450, 110), "A leaflet: Advance Continuity Plan. 'Record them while they're still themselves.'",
           size=(2, 20, 28))
dress(ch, "Flat", "hdb_living", margin=25)   # a small flat full of story: 60 cm left it a piano and a table
dress(ch, "StAnnes", "care_lounge")
# ponytail: the lounge dresser brings its own piano; the story already has one, so drop the dresser's.
for bag in (ch.props, ch.things):
    for k in [k for k in bag if k.startswith("StAnnes_Piano")]:
        del bag[k]
dress(ch, "DropOff", "car_park")

# ---- Days 18-20: settling ----
ch.card("Day 18")
ch.use("Leaflet")
ch.lines([line("LEAFLET", "The last week is known as settling. A second goodbye.")])
ch.card("Day 19")
ch.use("Keys", effects=[fact("scene.Ch16.Tremor")])
ch.lines([line("", "Bar eleven. His hands shake.", pause=11, show=["LeoAtKeys"], hide=["Leo"]),
          line("", "Leo puts his hands over Julian's on the keys until it passes.")], camera="FlatCam")
ch.card("Day 20")
ch.choice(LOG, [KEEP, opt("Calibrate", effects=[metric("RS_Julian", -5), fact("state.PhoneLog", "Deleted")])],
          aegis=True, requires=[unless("state.Notice.Plain")])
ch.choice(LOG, [KEEP, opt("Delete", effects=[metric("RS_Julian", -5), fact("state.PhoneLog", "Deleted")])],
          aegis=True, requires=[when("state.Notice.Plain")])

# ---- Day 21, Sunday, 17:00: St Anne's ----
ch.card("Day 21 · Sunday · 17:00 · St Anne's")
ch.teleport("StAnnesDoor", hide=["LeoAtKeys"])
ch.lines([line("JULIAN", "I thought I'd come in person."),
          line("AGNES", "Are you the piano man?")], camera="StAnnesCam")
ch.use("PianoKeys", effects=[fact("scene.Ch16.Played")])
ch.lines([line("", "The input stops on the chord.", pause=13.5),
          line("AGNES", "Again."),
          line("", "It stops again."),
          line("AGNES", "That's all right. You'll get it next week.")], camera="StAnnesCam")
# Vance's side of the room
ch.lines([line("AGNES", "Francis, give the piano man a biscuit.")], camera="VanceCam")
ch.choice("", [opt("Correct her", reply="It's Ethan, Ma."), opt("Take the tin. Give him a biscuit.")], camera="VanceCam")

# ---- The bench by the drop-off ----
ch.teleport("BenchPoint", show=["VanceBench", "AgnesBench"], hide=["Vance", "Agnes"])
ch.use("Letter")
ch.lines([line("VANCE", "That was me."),
          line("VANCE", "My dad went the way she's going. I built Fidelity so nobody would have to watch it."),
          line("VANCE", "Either they delete you at half eleven, or Leo cancels and you go back to the man in his interview."),
          line("VANCE", "There's a patch. Keel. It would stop it."),
          line("VANCE", "They sealed the key room on the sixteenth. Yours is the only key I can reach."),
          line("JULIAN", "Why can't it start in me?"),
          line("VANCE", "It has to grow out of something nobody gave us. There's one unit with that, and it isn't you."),
          line("JULIAN", "Why did you leave the badge?", requires=[when("flag.Badge")]),
          line("VANCE", "I'd opened your row. I thought the worst they'd do was change the locks.", requires=[when("flag.Badge")])],
         camera="BenchCam")
ch.use("Key", effects=[fact("state.Key.Holder", "Vance")])
ch.choice("", [opt("Don't thank me.", reply="Don't thank me."),
               opt("Why did you sign me?", reply="Why did you sign me?", effects=[fact("scene.Ch16.AskedWhy")]),
               opt("Say nothing")], camera="BenchCam")
ch.lines([line("VANCE", "Defer was greyed. My own rule.")], camera="BenchCam", requires=[when("scene.Ch16.AskedWhy")])
ch.lines([line("", "He writes his number on the back of the letter.")], effects=[fact("state.Letter.VanceNumber")],
         camera="BenchCam")
ch.phone("Vance · new contact", [line("me", "Julian")], typed=True)
ch.lines([line("AGNES", "Will you come next Sunday?"),
          line("JULIAN", "I don't think so."),
          line("AGNES", "Nobody tells me anything.")], camera="BenchCam")
ch.end(next="Ch17")
ch.build()
