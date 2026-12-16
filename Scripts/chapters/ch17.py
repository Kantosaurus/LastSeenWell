import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Ch17 · The Mediation Room. Rhea, Day 22. Vault: Act III - The Convergence ("The mediation room"),
# characters/Claire Doyle.md, Canon (D25: Rhea confesses in every run). Kept quiet: no line of forgiveness.
ch = Chapter("Ch17", "Chapter 17 · The Mediation Room", pov="Rhea", ambience="office")

# ---- set: a corridor and Resolution Room 2 at service headquarters
ch.room("Corridor", 0, 0, 500, 300, floor="carpet", walls="white", light="cold", place="jcd_hq_corridor")
ch.room("Room2", 500, -40, 1050, 440, floor="carpet", walls="white", light="cold", place="jcd_hq_room")   # 5.5 x 4.8 m
ch.opening("Corridor", "E", 100, 200)
ch.opening("Corridor", "W", 100, 200)   # the stairwell door she came in by (a dead-end box read as nowhere she could have come from)
ch.opening("Room2", "W", 100, 200)
ch.window("Room2", "N", 750, 950, time="day")
ch.prop("WaitBench", (100, 250, 0), (400, 295, 45), "fabric")
ch.prop("Table", (700, 80, 0), (900, 320, 74), "wood")
ch.prop("Tissues", (780, 180, 74), (810, 205, 100), "white", shape="/Game/Custom/Models/lsw_tissues/")   # tools/blender/tissues.py: one pulled up
ch.prop("ClaireChair", (930, 170, 0), (980, 230, 45), "fabric")
ch.prop("RheaChair", (600, 175, 0), (650, 225, 45), "fabric")
ch.person("Claire", (958, 200), yaw=180, body="quinn", pose="sit")
ch.person("Manager", (800, 380), yaw=-90)
ch.thing("Chair", (640, 200, 45), "Sit down", size=(40, 40, 10), mat="fabric")
ch.thing("Phone", (712, 200, 76), "Turn your phone towards her", size=(8, 15, 1), mat="screen")
ch.thing("RheaBag", (625, 250, 0), "Take your bag and go", size=(30, 15, 25), mat="dark")   # "Leave" floated in the doorway
ch.camera("TableCam", (560, 420, 170), look_at=(880, 200, 120))
ch.reserve((560, 330, 0), (760, 440, 200))   # TableCam's corner: a floor lamp there filled the right of the frame
ch.camera("Close", (700, 230, 150), look_at=(960, 200, 145))
ch.player((100, 150), yaw=0)

# ---- her eye, the door, dressing (the room stays quiet: no walkers)
ch.examine("Leaflets", (300, 8, 120), "A leaflet rack: Making a complaint. Most of the slots are empty.", size=(40, 10, 50))
ch.examine("Finding", (850, 300, 74), "The finding by his elbow. Her mother's name on the first page, and mine.", size=(21, 30, 1))
ch.examine("ClaireBag", (955, 250, 0), "Claire's bag at her feet, zipped shut. Her coat still on.", size=(30, 15, 25), mat="dark")
ch.door("StairDoor", (0, 100), width=100, height=210, yaw=90, mat="metal", enabled=False)
ch.door("Room2Door", (500, 100), width=100, yaw=90, swing=-90, verb="Knock and go in")   # shut: going in is the objective
dress(ch, "Corridor", "bare")
dress(ch, "Room2", "mediation")

# ---- beats
ch.card("Day 22 · Service headquarters")
ch.use("Room2Door")
ch.use("Chair")
ch.lines([line("MANAGER", "The finding. The crew's care was appropriate to the presentation. The outcome was not preventable."),
          line("MANAGER", "A device licensed to the paramedic was present in the vehicle. No breach of procedure is found."),
          line("CLAIRE", "That isn't what I asked.", pause=1.5)], camera="TableCam")
ch.lines([line("CLAIRE", "You wrote equipment fault.", pause=1.5)], camera="Close",
         requires=[when("state.PRF.PersonsPresent", "EquipmentFault")])
ch.lines([line("MANAGER", "I'll get that copied.")], camera="TableCam")

# three openings, one sentence
ch.choice("", [opt("Tell her", goto="sentence", effects=[fact("scene.Ch17.Opening", "Speak")]),
               opt("Turn your phone towards her", goto="phone", effects=[fact("scene.Ch17.Opening", "Phone")]),
               opt("Say nothing", goto="quiet", effects=[fact("scene.Ch17.Opening", "Silence")])],
          timer=12, silence=2, camera="Close", hide=["Manager"])
ch.label("phone")
ch.use("Phone")
ch.lines([line("CLAIRE", "(She reads it. Then the time under it.)", pause=2.5)], camera="Close")
ch.goto("sentence")
ch.label("quiet")
ch.lines([line("CLAIRE", "Have you got one at home?", pause=2.5)], camera="Close")

ch.label("sentence")
ch.lines([line("RHEA", "I read my mother's last message at ten past ten, and I finished the shift.", pause=4),
          line("CLAIRE", "You were on a call.", pause=1.5),
          line("RHEA", "I was on a call.", pause=10)], camera="Close", effects=[fact("scene.Ch17.Confessed")])
ch.lines([line("CLAIRE", "Did you keep it? The message.", pause=1.2),
          line("RHEA", "Yes.", pause=1.5),
          line("CLAIRE", "Good.", pause=4)], camera="Close")

# next steps: four weeks off nights, or with Theft a suspension (Canon: FMS -10 / -20)
ch.lines([line("MANAGER", "Shall we go through next steps?", show=["Manager"]),
          line("MANAGER", "Four weeks off night shifts, from Monday.")], camera="TableCam",
         requires=[unless("flag.Theft")], effects=[metric("FMS", -10), fact("state.Day22.Sanction", "OffNights")])
ch.lines([line("MANAGER", "Shall we go through next steps?", show=["Manager"]),
          line("MANAGER", "And there's a query about your vehicle."),
          line("MANAGER", "So not four weeks off nights. You're suspended, pending an inquiry.")], camera="TableCam",
         requires=[when("flag.Theft")], effects=[metric("FMS", -20), fact("state.Day22.Sanction", "Suspended")])
ch.use("RheaBag")
ch.end(next="Ch18")
ch.build()
