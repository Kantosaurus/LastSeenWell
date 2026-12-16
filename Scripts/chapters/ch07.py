import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Chapter 7, Wren. Julian, Days 4-9 (vault: Act II - The Intersection.md, Chapter 7; design/Julian Hacking Puzzles.md,
# "Getting the job"; J4, J5). Reads flag.Theft (Ch06) for the crates in Wren's back room.
ch = Chapter("Ch07", "Chapter 7 · Wren", pov="Julian", ambience="room")

# Leo's flat: the desk with the self-maintenance tablet, the piano (HDB living room, 5.6 x 4.2 m).
ch.room("Flat", 0, 0, 560, 420, floor="floor", light="warm", place="leo_living")
ch.window("Flat", "W", 150, 330, time="night")
ch.prop("Desk", (40, 315, 0), (200, 400, 74), "wood")
ch.prop("Sofa", (330, 60, 0), (530, 140, 45), "fabric")   # clear of the way in: its back stood 60 cm before the door
ch.prop("Piano", (310, 340, 0), (510, 410, 110), "dark")
ch.thing("Tablet", (120, 334, 76), "Search: singing", size=(25, 18, 2), mat="screen")
ch.thing("PianoBench", (410, 300, 23), "Sit at the piano", size=(90, 35, 45), mat="dark")
ch.person("Leo", (330, 180), yaw=0)
ch.person("LeoKeys", (520, 300), yaw=180, hidden=True)   # at the piano's end for the lesson: Keys looked at an empty piano while he spoke
ch.point("FlatIn", (500, 220), yaw=180)
ch.camera("Lounge", (530, 40, 170), look_at=(330, 200, 140))
ch.camera("Keys", (210, 240, 150), look_at=(410, 380, 90))

# The phone-repair stall in the electronics mall, and the Chorus behind the bead curtain.
ch.room("Stall", 0, 1000, 500, 1400, floor="tile", walls="white", light="cold", place="wren_stall")
ch.room("BackRoom", 500, 1000, 900, 1400, floor="concrete", light="dim", place="wren_backroom")
ch.opening("Stall", "S", 60, 440, top=230)
ch.opening("Stall", "E", 1150, 1250)
ch.opening("BackRoom", "W", 1150, 1250)
ch.prop("Counter", (60, 1220, 0), (340, 1270, 100), "glass")
ch.prop("Workbench", (700, 1300, 0), (880, 1390, 85), "wood")
ch.prop("PlasticChair", (790, 1050, 0), (850, 1110, 40), "blue")
ch.thing("Bell", (250, 1225, 102), "Ask for W. Lim", size=(8, 8, 6), mat="metal", shape="cylinder")
ch.thing("Curtain", (500, 1200, 100), "Go through the bead curtain", size=(4, 100, 200), mat="fabric")
ch.thing("Lanyard", (180, 1228, 101), "Take the lanyard", size=(10, 14, 1), mat="blue", hidden=True)
ch.thing("Crates", (620, 1330, 30), "Crates", size=(90, 60, 60), mat="green", hidden=True, enabled=False)
ch.person("Wren", (220, 1330), yaw=270, body="quinn")
ch.person("WrenBack", (660, 1230), yaw=-125, body="quinn", hidden=True)   # she follows him through the curtain: in Back's view
ch.person("Technician", (790, 1270), yaw=90)
ch.person("Licensee", (600, 1080), yaw=0, body="quinn")
ch.person("RunawayEcho", (820, 1140), yaw=180)
ch.point("StallIn", (250, 1060), yaw=90)
ch.camera("Front", (80, 1080, 170), look_at=(220, 1320, 150))
ch.camera("Back", (530, 1060, 170), look_at=(750, 1260, 110))
ch.lamp((790, 1345, 190), kelvin=4200, intensity=2.5, radius=260, name="BenchLamp")   # a work lamp over the bench: "dim" alone left the back room black

ch.player((420, 230), yaw=180)

# The mall corridor outside the stall: shoppers going past the shutter.
ch.ground("Mall", 0, 800, 900, 1000, mat="tile", place="mall")
ch.lamp((450, 900, 280), kelvin=5500, intensity=5, radius=600)
ch.walker("Shopper", [(40, 900), (860, 900)], body="quinn", speed=120, pause=4)
ch.walker("Uncle", [(860, 850), (450, 940), (60, 860)], speed=105, pause=6)
ch.motion("BackFan", "fan", (700, 1200, 230))
# Things to look at: the photos he sits like, Leo's twelve bars, the Chorus's bench.
ch.lamp((410, 330, 160), kelvin=2800, intensity=3, radius=300, name="PianoLamp")
ch.switch("FlatSwitch", (557, 300, 95), ["PianoLamp"])
ch.examine("Photo", (175, 380, 75), "A photo of the two of us at this piano. Ankles crossed, even then.", size=(15, 2, 20))
ch.examine("SheetMusic", (430, 100, 46), "Leo's twelve bars in pencil. Bar twelve rubbed out so often the paper's thin.",
           size=(21, 30, 1))
ch.examine("FirmwareBoard", (740, 1345, 86), "A firmware board in a vice, the solder still bright.", size=(15, 10, 2), mat="green")
dress(ch, "Flat", "hdb_living")
dress(ch, "BackRoom", "bare")
dress(ch, "Mall", "bare")
dress(ch, "Stall", "phone_stall", entry="W", margin=15)
# stock to the ceiling on the three walls round Wren (the kit's counter layout does not fit around the story's counter)
from sets_a import _begin, _put, _shelf, _fp
D = _begin(ch, "Stall", "stall_stock", 7, {}, 10.0)
for side, t, w in (("N", 5, 120), ("W", 135, 120), ("W", 262, 100), ("E", 275, 85)):   # the rest of the walls: lightbox, flags
    _put(D, "Stock", _shelf(D, _fp(D.area, side, t, w, 35), side, D.area.h - 20, 6, "white", "phone_stock"))
print("STALL stock", D.count, "of 4")  # a 5 x 4 m unit: 40 cm off the story left it bare. entry W puts the bead curtain in the real east doorway

# Day 4: the new verb, source-tag search (J4, no hazard marker, no timer).
ch.card("Day 4 · 21:40")
ch.use("Tablet")
ch.lines([line("SELF-MAINTENANCE", "unit 27 · fragments · find: singing"),
          line("SELF-MAINTENANCE", "[family interview: Leo]  the radio, the wedding song"),
          line("SELF-MAINTENANCE", "[family interview: Leo]  the wet bend, both of us singing"),
          line("SELF-MAINTENANCE", "[family interview: Leo]  the drive home, still singing"),
          line("SELF-MAINTENANCE", "3 of 3 · onboarding interview · typed by W. Lim")])
ch.choice("[family interview: Leo]  \"Singing. Our song. The whole way home.\"",
          [opt("Keep", effects=[metric("RS_Julian", 5), fact("state.Fragment.JulianSinging", "Kept")]),
           opt("Calibrate", effects=[metric("RS_Julian", -5), fact("state.Fragment.JulianSinging", "Calibrated")])],
          aegis=True)

# Day 7, Sunday: Wren's stall.
ch.card("Day 7 · Sunday · Electronics mall")
ch.teleport("StallIn")
ch.use("Bell")
ch.lines([line("WREN", "Funny thing about intake. Everybody's last day was a good one."),
          line("JULIAN", "Was his?"),
          line("WREN", "I wrote down what I was told."),
          line("WREN", "There's no timer in you. There's a lock. Your firmware won't take a dose Aegis hasn't signed, and Aegis stopped signing for you on Day 1."),
          line("WREN", "What's in you now is your last. When it runs out, your body goes and their deletion goes with it. That's your thirty days."),
          line("WREN", "A copy of the root key, so you can sign your own doses. The stabilizer code, so the Returns dispenser will release one. That's behind Vance's firewall."),
          line("WREN", "And the fluid, which only Aegis makes. Three things. One building.")], camera="Front")
ch.use("Curtain", show=["WrenBack"], hide=["Wren"])
ch.lines([line("WREN", "I can't get you fluid. Ours holds a body for days, not a month."),
          line("WREN", "I can get you onto the Floor. The key room's there. My old agency still sends night reviewers. A number, not a name, so the families can't lean on them."),
          line("WREN", "Telemetry's a number, not a map. Nobody sees where unit 27 spends the night."),
          line("WREN", "When you're ready for the key, I've a rig that copies one."),
          line("JULIAN", "What do you want for it?"),
          line("WREN", "The rig stays behind a bit, that's all.")], camera="Back")

# Day 7, night: whether Julian tells Leo (J5).
ch.card("Day 7 · 23:10")
ch.teleport("FlatIn")
ch.choice("", [opt("Tell Leo about Wren", reply="I've found night work. A woman at a stall in the mall.",
                   effects=[fact("state.LeoKnowsWren")]),
               opt("Keep the hours to himself", effects=[fact("state.LeoKnowsWren", "No")])],
          camera="Lounge")

# Day 8: the lesson. Bar eleven clean for the first time; he stops on bar twelve's first chord.
ch.card("Day 8 · 20:00")
ch.use("PianoBench", show=["LeoKeys"], hide=["Leo"])
ch.lines([line("LEO", "From bar nine."),
          line("JULIAN", "Not that finger. This one.",
               requires=[band("RS_Julian", "Nominal", negate=True), band("RS_Julian", "Anomalous", negate=True)]),
          line("LEO", "Ha! Clean. Eleven, clean."),
          line("LEO", "And twelve.")], camera="Keys")

# Day 9: the lanyard. If Rhea sold her stock, the crates are in the back room, seals on.
ch.card("Day 9 · 18:00 · Electronics mall")
ch.phone("Leo", [line("Leo", "Parked by the loading bay. Your jacket's on the seat.")], requires=[when("state.LeoKnowsWren")])
ch.teleport("StallIn", show=["Lanyard", "Wren"], hide=["WrenBack"])
ch.use("Lanyard", effects=[fact("scene.Ch07.Lanyard")])
ch.lines([line("WREN", "0412. That's you now, love.")], camera="Front")
ch.lines([line("SEAL", "Jacinto Civil Defence · Ambulance Service · Do not use if seal is broken")],
         camera="Back", show=["Crates"], requires=[when("flag.Theft")])
ch.end(next="Ch08")
ch.build()
