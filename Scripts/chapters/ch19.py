import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Ch19 · Advance Directive. Rhea, Days 24-28. Vault: Act III (Rhea run-up table: Days 24-26, the cost, Maya's PRF,
# the mynas), characters/Maya.md ("The PRF"), Resonance Triggers (Maya's Refusal, [lived: Day 28]).
ch = Chapter("Ch19", "Chapter 19 · Advance Directive", pov="Rhea", ambience="kitchen")

FRAG = "state.Fragment.MayaWorkNotes2040"
NOT_PLAIN, PLAIN = [unless("state.Notice.Plain")], [when("state.Notice.Plain")]
TRUSTED, HID = [when("flag.Trusted")], [unless("flag.Trusted")]
# ponytail: the vault's Refusal threshold is RS 65; conditions only see band edges, so it fires from 70 (Flagged).
REFUSES = [unless("flag.MayasRefusal"), band("RS_Maya", "Nominal", True), band("RS_Maya", "Anomalous", True)]

# ---- set 1: Rhea's kitchen
ch.room("Kitchen", 0, 0, 600, 450, floor="tile", walls="paint", light="warm", place="rhea_kitchen")
ch.window("Kitchen", "W", 120, 330, time="day")   # west, onto the city: the car park lies north of the old one, so it was a blank panel
ch.prop("Table", (200, 150, 0), (400, 300, 74), "wood")
ch.prop("Counter", (0, 50, 0), (60, 440, 90), "white")
ch.person("MayaK", (470, 330), yaw=180, body="quinn")
ch.person("VanceK", (300, 110), yaw=90, hidden=True, pose="sit")    # "at the kitchen table, drinking your tea"
ch.prop("VanceChair", (277, 82, 0), (323, 139, 84), "wood")
for k, x in enumerate((256, 344)):
    ch.prop(f"KitchenChair{k}", (x - 23, 304, 0), (x + 23, 361, 84), "wood")
ch.thing("Bag", (372, 165, 84), "Empty your bag", size=(30, 20, 20), mat="fabric")   # z: centred, so it sits on the 74 cm top
ch.thing("Pen", (385, 220, 76), "Hand her a pen", size=(14, 2, 2), mat="dark")
ch.point("KitchenIn", (470, 205), yaw=180)   # off KitchenCam's line (it was 44 cm in front of the lens)
ch.camera("KitchenCam", (560, 60, 170), look_at=(300, 250, 110))
ch.camera("CostCam", (560, 430, 170), look_at=(300, 150, 120))
ch.lamp((520, 230, 235), kelvin=3600, intensity=5.0, radius=450, name="CounterLight")   # the cameras look into the west window: faces were black against it

# ---- set 2: the crew room at the ambulance station
ch.room("Crew", 1000, 0, 1500, 400, floor="tile", walls="white", light="cold", place="jcd_crew")
ch.prop("CrewTable", (1150, 120, 0), (1300, 260, 74), "white")
ch.person("Priya", (1350, 200), yaw=180, body="quinn", pose="hold")
ch.person("MayaS", (1250, 320), yaw=0, body="quinn")
ch.point("CrewIn", (1050, 200), yaw=0)
ch.camera("CrewCam", (1080, 60, 170), look_at=(1320, 240, 120))

# ---- set 3 (Hid branch): a bench at the continuity station
ch.room("Bench", 2000, 0, 2600, 400, floor="concrete", walls="concrete", light="dim", place="station_bench")
ch.prop("BenchSeat", (2250, 330, 0), (2450, 380, 45), "wood")
ch.person("MayaB", (2400, 355), yaw=-90, body="quinn", pose="sit")   # on the bench
ch.person("VanceB", (2520, 180), yaw=180, hidden=True)
ch.thing("Glove", (2300, 300, 50), "Ring the number on your glove", size=(14, 20, 4), mat="white")
ch.point("BenchIn", (2100, 200), yaw=0)
ch.camera("BenchCam", (2150, 80, 160), look_at=(2420, 280, 120))

# ---- set 4: a car park at dawn
ch.ground("CarPark", 0, 1000, 1200, 1800, mat="asphalt", place="myna_carpark")
ch.sky("day", sun=(4200, 4.0, -14))   # a low warm sun: "Day 28 · Dawn" in the car park read as noon (the kitchen scenes are morning and 17:00)
ch.prop("Car", (100, 1530, 0), (600, 1730, 150), "blue", shape="/Game/Envato/KB3D_Sedan/@270#KB3D_CEV_SedanExteriorBody=carpaint_blue")  # nose to +X
ch.person("MayaC", (260, 1500), yaw=0, body="quinn")
ch.thing("Tree", (860, 1400, 120), "Listen", size=(30, 30, 30), mat="wood")
ch.point("CarIn", (200, 1450), yaw=0)
ch.camera("TreeCam", (300, 1300, 160), look_at=(920, 1400, 350))
ch.camera("CarCam", (760, 1260, 160), look_at=(280, 1500, 125))   # "Stop the car": on her first, then up into the tree
ch.player((470, 205), yaw=180)

# ---- her eye, life, dressing (the Hid bench at the station has no dresser that fits a 6 m room: a tired tube only)
ch.examine("CalendarPage", (597, 220, 150), "Mum tears the page off before I'm up.", size=(4, 30, 30))
ch.examine("Mugs", (30, 400, 90), "Two mugs by the kettle. She still puts mine out first.", size=(20, 10, 10), mat="white")
dress(ch, "Kitchen", "hdb_kitchen")
dress(ch, "Crew", "crew_room")
dress(ch, "Bench", "bare")  # its tired tube
dress(ch, "CarPark", "car_park")
# The tree she listens to, after the dressing (its wide box would refuse all of it): sized by its height, 6 m.
ch.prop("Jacaranda", (-80, 400, 0), (1920, 2400, 600), "green",
        shape="/Game/PolyHaven/Models/jacaranda_tree/jacaranda_tree/StaticMeshes/jacaranda_tree@0")
ch.lamp((2300, 200, 250), kelvin=4500, intensity=2.0, radius=500, name="BenchTube")
ch.motion("BenchTubeFlicker", "flicker", (2300, 200, 255), light="BenchTube")
for i, at in enumerate([(990, 1320, 6), (1040, 1460, 6), (930, 1480, 525)]):   # the mynas
    ch.motion(f"Myna{i + 1}", "bird", at, phase=i * 1.3)

# ---- Day 24: steady on the damper, or not (Trust vs Hide)
ch.card("Day 24 · Morning")
ch.use("Bag")
ch.lines([line("MAYA", "Kettle's on.", requires=TRUSTED),
          line("MAYA", "Kettle's on. Kettle's on, love. Kettle's—", requires=HID),
          line("MAYA", "You've got blank ones."), line("RHEA", "They're for work.")], camera="KitchenCam")
ch.phone("Aegis · Licensee", [line("Aegis", "Fragment surfaced · [work notes, 2040]"),
                              line("Aegis", "\"DNACPR in the front of the notes. Read it before you start. It's what they asked for, not what we'd like.\"")])
ch.choice("", [opt("Keep", goto="keep"), opt("Calibrate", goto="cal", requires=NOT_PLAIN),
               opt("Delete", goto="cal", requires=PLAIN)], aegis=True, camera="KitchenCam")
ch.label("cal")
ch.goto("refused", requires=REFUSES)
ch.lines([line("RHEA", "Mum. Look at me. Read me the calendar."), line("MAYA", "(flat) Twenty-four.")],
         camera="KitchenCam", effects=[metric("RS_Maya", -5), fact(FRAG, "Calibrated")])
ch.goto("cost")
ch.label("refused")
ch.lines([line("MAYA", "No, love. Not this one.", pause=1.5)], camera="KitchenCam",
         effects=[fact("flag.MayasRefusal"), fact("state.MayasRefusalFragment", "MayaWorkNotes2040")])
ch.label("keep")      # a refusal falls through here: it resolves as Keep, without Rhea's coaching line
ch.lines([line("RHEA", "Stay with it. Tell me what you remember.", requires=[unless("state.MayasRefusalFragment", "MayaWorkNotes2040")]),
          line("MAYA", "You read the form first. Before you touch them. Whoever's shouting.")], camera="KitchenCam",
         effects=[metric("RS_Maya", 5), fact(FRAG, "Kept")])

# ---- Day 26, 17:00: the cost, said plainly. Trusted: the kitchen table, Vance drinking Rhea's tea.
# Hid: a bench at the continuity station; Rhea rings the number on her glove, and he comes.
ch.label("cost")
ch.card("Day 26 · 17:00")
ch.teleport("BenchIn", requires=HID)
ch.use("Glove", requires=HID)
ch.lines([line("VANCE", "(At the kitchen table, drinking your tea.)", pause=1.5, show=["VanceK"]),
          line("VANCE", "It can only start in her. It takes out everything you told us about her. The interview, her records."),
          line("VANCE", "What she's picked up since, she keeps. Everyone else just stops being checked.", pause=1.5),
          line("MAYA", "Then I'd keep what's mine.", pause=4)], camera="CostCam", requires=TRUSTED,
         effects=[fact("scene.Ch19.Cost", "Kitchen")])
ch.lines([line("RHEA", "It's Rhea. Julian gave me this number."), line("VANCE", "Stay where you are.", pause=2),
          line("VANCE", "It can only start in her. It takes out everything you told us about her. The interview, her records.", show=["VanceB"]),
          line("VANCE", "What she's picked up since, she keeps. Everyone else just stops being checked.", pause=1.5),
          line("MAYA", "Then I'd keep what's mine.", pause=4)], camera="BenchCam", requires=HID,
         effects=[fact("scene.Ch19.Cost", "Bench")])

# ---- Day 27: Maya's PRF
ch.card("Day 27")
ch.teleport("KitchenIn", hide=["VanceK", "VanceB"])
ch.use("Pen")
ch.lines([line("MAYA", "(Block capitals. The date and time in the corner. PATIENT: MAYA.)"),
          line("MAYA", "(WISHES: DO NOT RESTORE FROM BACKUP. She signs it Maya.)"),
          line("MAYA", "(At Persons present she turns the form away from you.)", pause=1.5)], camera="KitchenCam")
ch.choice("", [opt("Ask to see it", goto="ask", effects=[fact("scene.Ch19.AskedToSee")]),
               opt("Leave it", goto="station")], camera="KitchenCam")
ch.label("ask")
ch.lines([line("RHEA", "Can I see it?"), line("MAYA", "After.", pause=1.5)], camera="KitchenCam")
ch.label("station")
ch.teleport("CrewIn")
ch.lines([line("MAYA", "Priya. Will you witness something for me?"),
          line("PRIYA", "(She reads the name, and no further. She signs.)"),
          line("MAYA", "(The form goes in her tunic pocket.)")], camera="CrewCam",
         effects=[fact("state.MayaPRF", "Pocket")])

# ---- Day 28, dawn: the mynas
ch.card("Day 28 · Dawn")
ch.teleport("CarIn")
ch.lines([line("MAYA", "Stop the car. Stop, love.")], camera="CarCam")
ch.use("Tree")
ch.lines([line("MAYA", "Listen to them."), line("RHEA", "They're mynas, Mum. They do it every morning."),
          line("MAYA", "I know.", pause=2),
          line("LICENSEE APP", "Fragment written · [lived: Day 28]")], camera="TreeCam",
         effects=[fact("state.Fragment.MayaLivedDay28", "Kept")])
ch.end(next="Ch20")
ch.build()
