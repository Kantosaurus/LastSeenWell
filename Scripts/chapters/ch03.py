# Chapter 3 · Twelve Nineteen (Rhea, Day 2 22:00 to Day 3 07:40).
# Vault: narrative/Act I - The Inciting Incident.md (Chapter 3), design/Scene - The Doyle Call.md,
# mechanics/Resonance Triggers.md (R2); GDD design/gdd/resonance-triggers.md rule 17.
# The PRF is written in the cab in the station bay (Maya in the passenger seat = "the next chair"),
# to keep the chapter to three sets.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch03", "Chapter 3 · Twelve Nineteen", pov="Rhea", ambience="street")

# ---- the ambulance: cab at the east end, the back to the west (real: box 3.6 x 2.1 m, 2 m high, plus the cab) ----
ch.room("Ambulance", 0, 0, 500, 210, h=210, floor="tile", walls="white", light="cold", place="jcd_ambulance")
ch.window("Ambulance", "E", 30, 180, time="night", z0=95, z1=200)
ch.prop("Dash", (454, 0, 0), (500, 210, 86), "dark")   # the collider, inside the cab model's dash (the model has none)
ch.prop("CabKit", (380, 0, 0), (500, 210, 210), "dark", shape="/Game/Custom/Models/lsw_cab/")   # tools/blender/cab.py: the moulded dash, wheel, door cards (built 1:1)
# the road going by: street lamps on both kerbs come at the windscreen and pass over the cab, one every 2 s or so
for k, (y, ph) in enumerate(((-260, 0.0), (470, 1.1), (-260, 2.0), (470, 3.1))):
    ch.motion(f"Lamp{k}", "streetlamp", (3200, y, 620), offset=(-3600, 0, 0), period=2.0, gap=2.2, phase=ph)
ch.prop("Stretcher", (40, 30, 0), (250, 90, 70), "metal")
PATIENT = "/Game/Custom/Models/lsw_patient/@90"   # tools/blender/patient.py: her blanket and pillow, head to the east
ch.prop("IreneStretcher", (45, 30, 70), (245, 90, 102), "fabric", shape=PATIENT)
ch.person("IreneCarried", (61, 60, 70), yaw=0, pose="lie")   # her heels 84 cm short of the blanket's middle, head on the pillow
ch.prop("Bench", (40, 165, 0), (170, 210, 45), "fabric")
ch.thing("Phone", (449, 48, 92), "Open the thread", size=(8, 15, 1), mat="dark")
ch.thing("Draft", (449, 50, 93), "Hold backspace", size=(8, 15, 1), mat="screen", hold=3.0, hidden=True)
ch.thing("Chest", (185, 60, 93), "Keep compressions going", size=(20, 20, 6), shape="", hold=12.0, hidden=True)   # her sternum on the patient model
ch.thing("Stand", (130, 163, 25), "Stand up", size=(60, 4, 30), mat="white", hidden=True)
ch.thing("Tablet", (449, 105, 92), "Write the PRF", size=(25, 18, 2), mat="screen", hidden=True)
ch.person("MayaBack", (70, 128), yaw=0, body="quinn")
ch.person("ClaireBack", (205, 185), yaw=250, hidden=True, body="quinn")   # by the bench: at (275, 150) she was 46 cm from BackCam
ch.person("Priya", (255, 105), yaw=200, hidden=True, body="quinn")       # at the head end, off the middle of BackCam
ch.person("MayaCab", (410, 165), yaw=0, hidden=True, body="quinn")
ch.point("Back", (150, 128), yaw=-90)
ch.point("Cab", (400, 50), yaw=0)
ch.camera("Glass", (437, 60, 140), look_at=(343, 89, 150))
ch.camera("BackCam", (300, 195, 185), look_at=(121, 73, 80))
ch.camera("FloorCam", (300, 32, 120), look_at=(121, 137, 60))
ch.camera("CabCam", (484, 8, 158), look_at=(405, 120, 125))   # from the dash corner, behind the A-pillar trim (x 488-500: inside it the trim filled half the frame)

# ---- Irene Doyle's maisonette kitchen: the stairs up, the stair light on ----
ch.room("DoyleKitchen", 0, 400, 600, 900, light="dim", place="doyle_kitchen")
ch.window("DoyleKitchen", "E", 620, 820, time="night")        # the corridor lights of the block opposite
ch.prop("Counter", (0, 820, 0), (420, 900, 90), "wood")
ch.prop("Stairs", (480, 700, 0), (600, 900, 140), "wood")
ch.prop("IreneFloor", (177, 560, 0), (373, 630, 31), "fabric", shape=PATIENT)
ch.person("IreneDown", (191, 595, 0), yaw=0, pose="lie")
ch.lamp((540, 760, 240), kelvin=3000, intensity=6.0, radius=400)
ch.thing("Irene", (320, 595, 20), "Assess her", size=(30, 30, 10), shape="")   # nothing drawn: the prompt over her chest
ch.person("MayaKneel", (400, 595), yaw=180, body="quinn")
ch.person("Claire", (520, 650), yaw=220, body="quinn")
ch.point("KitchenDoor", (300, 450), yaw=90)
ch.camera("StairLight", (200, 470, 165), look_at=(520, 680, 110))
ch.camera("KitchenCam", (80, 470, 170), look_at=(360, 600, 60))

# ---- home, 07:40 ----  (20 m south, out of the ambulance windshield's view of the estate)
ch.room("RheaKitchen", 900, -2000, 1400, -1550, light="day", place="rhea_kitchen")
ch.window("RheaKitchen", "N", 1000, 1200, time="day")
ch.prop("Table", (1000, -1850, 0), (1150, -1700, 74), "wood")
ch.prop("KitchenCounter", (1300, -2000, 0), (1400, -1550, 90), "white")
ch.prop("MayaMug", (1115, -1785, 74), (1127, -1773, 86), "white")
ch.thing("BlueMug", (1145, -1775, 80), "Pour it away", size=(9, 9, 11), mat="blue")
ch.person("MayaHome", (1050, -1600), yaw=90, body="quinn")
ch.point("Home", (1260, -1775), yaw=180)
ch.camera("Mugs", (1260, -1920, 160), look_at=(1140, -1775, 80))

ch.player((400, 50), yaw=0)

# Things of theirs to look at, then the real places around them.
ch.examine("Blankets", (200, 188, 45), "Blankets folded into squares, corners matched. Mum's way, not the station's.",
           verb="Look at the blankets", size=(30, 25, 8), mat="fabric")
ch.examine("Recycling", (180, 425, 0), "The recycling, tied and waiting by the door. Thursday this week.",
           verb="Look at the bag", size=(35, 30, 45), mat="white")
ch.examine("OldPhone", (1305, -1640, 70), "Mum's old phone, in the drawer on charge. Like every night.",
           verb="Look in the drawer", size=(10, 16, 2), mat="dark")
dress(ch, "Ambulance", "ambulance", stretcher=False)
dress(ch, "DoyleKitchen", "hdb_kitchen")
dress(ch, "RheaKitchen", "hdb_kitchen", entry="W")

# 1. The draft (Day 2, 22:00)
ch.card("Day 2 · 22:00")
ch.use("Phone", hide=["IreneStretcher", "IreneCarried"])
ch.phone("Mum · 21:52", [line("Mum", "face feels funny… don't fuss… finish your shift, love, I'll"),
                         line("me", "on a job, ring you after x")])
ch.phone("Mum · 21:52", [line("me", "I saw it at")], typed=True, camera="Glass")
ch.use("Draft", show=["Draft"])

# 2. The kitchen (23:30)
ch.card("Day 2 · 23:30")
ch.teleport("KitchenDoor")
ch.use("Irene")
ch.lines([line("RHEA", "When was she last seen well?"),
          line("CLAIRE", "This evening. I don't know. This evening."),
          line("MAYA", "Somebody ring Rhea. She's on shift."),
          line("MAYA", "Somebody ring Rhea. She's on shift."),
          line("IRENE", "Claire. Tell— the—"),
          line("CLAIRE", "Tell who, Mum? Tell who?")], camera="StairLight")
ch.choice("", [opt("Patient first", effects=[metric("FMS", 5), fact("state.Doyle.Airway", "PatientFirst")],
                   reply="I've got her airway. Mum, stay there."),
               opt("Maya first", effects=[metric("FMS", -5), fact("state.Doyle.Airway", "MayaFirst")],
                   reply="Mum. Mum, look at me.")], camera="KitchenCam")

# 3. The back of the ambulance (23:44): Maya's trigger, hazard marker, timed; a timeout is Calibrate
ch.card("Day 2 · 23:44")
ch.teleport("Back", show=["ClaireBack", "IreneStretcher", "IreneCarried"])
ch.choice("[work notes, 2038] Stroke: ask when last seen well. Never when found.",
          [opt("Keep", effects=[metric("RS_Maya", 10), metric("FMS", -10),
                                fact("state.Fragment.MayaWorkNotes2038", "Kept")]),
           opt("Calibrate", effects=[metric("RS_Maya", -5), fact("state.Fragment.MayaWorkNotes2038", "Calibrated")],
               reply="Mum. Read me her obs.")],
          timer=8, silence=1, aegis=True, camera="BackCam")
ch.lines([line("MAYA", "Pressure one-ninety over a hundred and ten. Pulse fifty-two.",
               requires=[when("state.Fragment.MayaWorkNotes2038", "Calibrated")]),
          line("MAYA", "When did you last see her well? Not found. Well.",
               requires=[when("state.Fragment.MayaWorkNotes2038", "Kept")]),
          line("CLAIRE", "This evening. I don't know. This evening.",
               requires=[when("state.Fragment.MayaWorkNotes2038", "Kept")]),
          line("MAYA", "I'll be home after your shift, Rhea.",
               requires=[when("state.Fragment.MayaWorkNotes2038", "Kept")]),
          line("RHEA", "Priya. Don't pull off. Come round.", show=["Priya"])], camera="BackCam")

# 4. The arrest (23:59): the only input is the hold, and it changes nothing
ch.use("Chest", show=["Chest", "Priya"])
ch.lines([line("RHEA", "Stop compressions."),
          line("RHEA", "Twelve nineteen."),
          line("RHEA", "Mum. Stop. She's gone."),
          line("MAYA", "She's not finished. She was in the middle of something. You can't leave someone in the middle."),
          line("MAYA", "Her phone. Love, where's her phone?"),
          line("MAYA", "Her messages. Voice notes, photos, anything with her voice on. Don't let the network cut it off, don't let anyone wipe it."),
          line("MAYA", "They'll want an interview. You tell them what she was like. You tell them she was saying something to you. They'll put it back."),
          line("MAYA", "They had me home in six months."),
          line("CLAIRE", "Had you home."),
          line("MAYA", "\"Recycling's Thursday this week x.\""),
          line("MAYA", "There. See? We haven't lost her.")], camera="BackCam")
ch.choice("", [opt("Mum. Give it to me.", effects=[fact("scene.Ch03.Phone", "Taken")]),
               opt("People don't come back, Mum.", effects=[fact("scene.Ch03.Phone", "DontComeBack")]),
               opt("Say nothing", effects=[fact("scene.Ch03.Phone", "Silent")])], camera="BackCam")

# 5. How people do it (00:25): no prompt to move on until the player stands Rhea up
ch.lines([line("MAYA", "I did.", requires=[when("scene.Ch03.Phone", "DontComeBack")]),
          line("CLAIRE", "Put it down. Please. Put it down.", requires=[when("scene.Ch03.Phone", "Silent")]),
          line("CLAIRE", "What is she?"),
          line("PRIYA", "Come and sit with me, Maya. Come on."),
          line("RHEA", "Claire, I'm so sorry. Your mum has died.", hide=["MayaBack", "Priya"]),
          line("CLAIRE", "She was trying to tell me something."),
          line("RHEA", "I know."),
          line("CLAIRE", "What was it?"),
          line("RHEA", "I don't know."),
          line("RHEA", "I don't think anybody gets to know.", pause=3.0)], camera="FloorCam")
ch.use("Stand", show=["Stand"])

# 6. The cab (00:40): the phone still face down on the dash
ch.teleport("Cab", show=["MayaCab"], hide=["IreneStretcher", "IreneCarried", "ClaireBack"])
ch.lines([line("MAYA", "Did I do it right, love?"),
          line("RHEA", "You did fine."),
          line("MAYA", "When it was me."),
          line("MAYA", "Did someone keep going like that? For me?"),
          line("RHEA", "No, Mum. Nobody was there."),
          line("MAYA", "Then I'm glad I was there for her.")], camera="CabCam")

# 7. The form (Day 3, 06:00): R3, no timer, moves no metric
ch.card("Day 3 · 06:00")
ch.use("Tablet", show=["Tablet"])
ch.choice("Time of death: 00:19 · Last seen well: This evening. I don't know. · Persons present:",
          [opt("List Maya", effects=[fact("state.PRF.PersonsPresent", "Maya")]),
           opt("Write \"equipment fault\"", effects=[fact("state.PRF.PersonsPresent", "EquipmentFault")]),
           opt("Leave it blank", effects=[fact("state.PRF.PersonsPresent", "Blank")])])

# 8. Two mugs (Day 3, 07:40): Frayed leaves the second mug full and cold
ch.card("Day 3 · 07:40")
ch.teleport("Home", hide=["MayaCab"])
ch.lines([line("MAYA", "Has somebody taken Mrs Doyle's phone in? Before they cut it off.")], camera="Mugs")
ch.use("BlueMug", requires=[band("FMS", "Frayed", negate=True)], effects=[fact("scene.Ch03.MugPouredAway")])
ch.end(next="Ch04")
ch.build()
