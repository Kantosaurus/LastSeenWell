import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Chapter 21 · Return Night. Day 29, 20:00-23:05: Julian, Rhea and Vance braided on the clock.
# Sources (vault): narrative/The Climax.md (the chain, Rules A-C, routing), endings/Endings Matrix.md
# (the selector), endings/*.md. Rhea is the playable body (the clinic, bay 2); Julian's and Vance's
# moments play through cameras on their sets, and the player acts for all three.
# Bands are fixed at 20:00. The night's acts set ONE state.Ending; Ch22 plays it. state.Return.*
# carries the variants Ch22 reads: Signed, Dose, DoorHeld, Wrist, Cancelled, Maya, Switch.

ch = Chapter("Ch21", "Chapter 21 · Return Night", pov="Rhea", ambience="office")
ch.sky("night")

MAYA_AT = "state.Return.Maya"            # Staged / Pulled / Taken
FR = "state.Fragment."                   # Resonance Triggers: Unseen / Kept / Calibrated
NOT_TAKEN = unless(MAYA_AT, "Taken")
KEEL_ROWS = [line("PORT", "[family interview: Rhea]"), line("PORT", "[record: medical]"),
             line("PORT", "[work notes, 2038]")]
RELEASE = [line("VANCE", "I'm releasing it."), line("KESSLER", "I had him put back for me."),
           line("KESSLER", "He's going to ask for her again.")]

# ---------------- sets ----------------
# The clinic, bay 2 (Rhea, the player)
ch.room("Clinic", 0, 0, 900, 600, walls="white", floor="tile", light="cold", place="aegis_clinic")
ch.window("Clinic", "E", 150, 450, time="night")
ch.prop("Chair", (660, 260, 0), (740, 340, 50), "fabric")
ch.prop("Port", (750, 280, 0), (790, 320, 140), "metal")
ch.prop("Trolley", (470, 420, 0), (530, 480, 80), "metal")
ch.person("Maya", (705, 300), yaw=180, body="quinn", pose="sit")   # in the bay chair
ch.thing("Form", (500, 450, 82), "Read Maya's form", size=(21, 30, 1), mat="paper")
ch.thing("Phone", (662, 300, 58), "Move your hand", size=(8, 15, 1), mat="screen")
ch.thing("Drone1", (840, 200, 150), "", size=(50, 50, 30), mat="metal", enabled=False, hidden=True)
ch.thing("Drone2", (840, 400, 150), "", size=(50, 50, 30), mat="metal", enabled=False, hidden=True)
ch.camera("ClinicCam", (200, 120, 170), look_at=(620, 300, 120))
ch.player((100, 300), yaw=0)

# B1, the control room (Vance)
ch.room("B1", 0, 1000, 700, 1500, walls="concrete", floor="concrete", light="dim", place="aegis_b1")
ch.prop("Console", (220, 1300, 0), (480, 1380, 95), "metal")
ch.prop("Screens", (220, 1400, 100), (480, 1410, 200), "screen")
ch.prop("DoyleFile", (300, 1310, 95), (330, 1350, 98), "paper")
ch.person("Vance", (350, 1240), yaw=90)
ch.person("Kessler", (480, 1200), yaw=120, body="quinn")
ch.camera("B1Cam", (200, 1050, 190), look_at=(380, 1300, 130))
ch.lamp((350, 1330, 200), kelvin=9000, intensity=4.0, radius=600, name="ScreenGlow", specular=0.0)   # the wall of screens on their faces: they were black shapes against it

# Returns and the Front (Julian, 21:00-21:40)
ch.room("Returns", 1000, 0, 1700, 600, walls="white", floor="tile", light="cold", place="aegis_returns")
ch.prop("Dispenser", (1550, 100, 0), (1650, 250, 180), "metal")
ch.prop("BackupLabel", (1548, 270, 120), (1550, 320, 140), "paper")   # a sheet on the dispenser, not a slab
for k, (lo, hi) in enumerate((((1560, 340), (1660, 460)), ((1560, 480), (1660, 595)), ((1400, 5), (1520, 105)))):
    ch.prop(f"Dispenser{'BCD'[k]}", (*lo, 0), (*hi, 180), "metal")   # the vault: a row of them, not one
ch.prop("WaitBench", (1010, 380, 0), (1060, 570, 45), "fabric")   # where the families wait their turn
ch.person("JulianR", (1420, 200), yaw=0, pose="hold")
ch.person("Faizal", (1300, 260), yaw=0, hidden=True)
ch.person("Officer", (1300, 120), yaw=0, hidden=True)
ch.camera("ReturnsCam", (1120, 420, 180), look_at=(1450, 200, 130))

# The Farewell Room (Julian and Leo, 22:30-23:05)
ch.room("Farewell", 1000, 1000, 1700, 1500, walls="paint", floor="carpet", light="dim", place="aegis_farewell")
ch.prop("Sofa", (1150, 1350, 0), (1420, 1450, 45), "fabric")
ch.prop("Cradle", (1500, 1080, 0), (1660, 1240, 60), "metal")
ch.prop("Notice", (1698, 1140, 120), (1700, 1200, 150), "paper")    # flat on the wall: printed (chapter_kit._sheet)
ch.prop("Piano", (1060, 1060, 0), (1220, 1130, 100), "dark")
ch.prop("SofaPrint", (1210, 1496, 125), (1360, 1500, 195), "paper", shape="/Game/PolyHaven/Models/hanging_picture_frame_02/@180")   # over the sofa: FarewellCam's wall was bare
ch.prop("CornerPlant", (1012, 1425, 0), (1082, 1495, 110), "green", shape="/Game/PolyHaven/Models/potted_plant_02/@90")
ch.person("Leo", (1250, 1405), yaw=-90, pose="sit")
ch.person("Julian", (1340, 1405), yaw=-90, hidden=True, pose="sit")
ch.person("JulianCradle", (1600, 1160), yaw=180, hidden=True, pose="sit")   # seated in it (it faces W): he stood inside it
ch.person("MayaDown", (1500, 1290), yaw=90, body="quinn", hidden=True)
ch.camera("FarewellCam", (1400, 1060, 180), look_at=(1300, 1350, 110))
ch.camera("CradleCam", (1250, 1280, 165), look_at=(1590, 1160, 85))   # "Sit": FarewellCam had the cradle behind it

# The drive (Julian and Leo, 20:00), rain, a getai rained out in a car park
ch.ground("Road", 2000, 0, 3200, 1500, mat="asphalt", place="return_road")
# Singapore keeps left: the car in the kerb lane (the street dresser's road edge is N, so that lane is y 800-1150),
# heading east; right-hand drive, so Leo on the right (+y) and Julian on the left, beside the getai's empty chairs
# Leo's silver saloon (KitBash3D sedan, nose turned to +X), the camera looking in through the windscreen
ch.prop("CarBody", (2330, 845, 0), (2800, 1105, 150), "metal", shape="/Game/Envato/KB3D_Sedan/@270#KB3D_CEV_SedanExteriorBody=carpaint_silver")
from sets_a import _model, _sq
for k in range(6):                                 # the getai's front row: red monoblocs, empty in the rain
    lo, hi, mat, shape = _model("monobloc", _sq(2880 + 60 * k, 230, 56, 56), "N")
    ch.prop(f"RedChair{k}", lo, hi, "red", shape + "#red")
ch.person("LeoCar", (2541, 1016, -5), yaw=0, pose="sit")    # in the front seats, Leo driving (right)
ch.person("JulianCar", (2541, 934, -5), yaw=0, pose="sit")   # 65 cm behind the wheel (x 2606), as in the old car
ch.lamp((2700, 975, 100), kelvin=7000, intensity=1.2, radius=160, name="DashGlow")   # the radio and the dials: their faces in the dark car
ch.camera("CarCam", (3000, 975, 170), look_at=(2600, 975, 140))
ch.camera("GetaiCam", (2660, 820, 135), look_at=(3030, 240, 45))   # out of Julian's window

# ---------------- her eye, life, dressing ----------------
ch.examine("BaySign", (3, 150, 150), "A sign: Loved ones may pause briefly during calibration. This is normal.",
           size=(2, 50, 30), mat="white")
ch.examine("Shoes", (700, 370, 0), "Mum's shoes by the chair, paired, toes to the wall. Ward habit.", size=(30, 25, 10), mat="dark")
ch.lamp((450, 300, 250), kelvin=5200, intensity=3.0, radius=700, name="BayTube")
ch.motion("BayTubeFlicker", "flicker", (450, 300, 255), light="BayTube")      # 20:50, backup power
dress(ch, "Clinic", "clinic", part="consult")
for n in [n for n in ch.walkers if n.startswith("Clinic_")]:   # Maya's last minutes: nobody pacing the bay (they walked through Rhea)
    del ch.walkers[n]
dress(ch, "B1", "bare")                    # Canon: B1, the primary server control room (racks: places.aegis_b1)
dress(ch, "Returns", "bare")               # Canon: a vault of dispensers and backups (places.aegis_returns)
dress(ch, "Farewell", "farewell")
dress(ch, "Road", "street")
for k in [k for k in ch.walkers if k.startswith(("Farewell_", "B1_"))]:
    del ch.walkers[k]                      # a private session and a two-person control room: nobody else in them

# ---------------- 20:00: what is fixed ----------------
ch.card("Day 29 · 20:00")
ch.fix_bands()
# Keel Ready (Synergy Formula 4): three uncaught Keel sessions and CD Defiant, read once at the fix.
# ponytail: the C++ store runs no Synergy firings yet, so the count is read from a written
# state.Keel.Uncaught or the vault's worked example (sessions on Days 14, 22, 25); a caught session
# sets PatchDetected, which greys KEEL anyway. Upgrade: derive it in UStoryState::FixBands.
for keys in ([when("state.Keel.Uncaught", "3")], [when("state.Keel.Uncaught", "4")],
             [when("state.Keel.SessionDay14"), when("state.Keel.SessionDay22"), when("state.Keel.SessionDay24")]):
    ch.effect([fact("flag.KeelReady")], requires=[band("CD", "Defiant")] + keys)

# 20:00, the drive (Julian)
ch.lines([line("", "The wedding song comes on. Leo switches it off."),
          line("JULIAN", "We weren't singing, were we.", requires=[when("state.PhoneLog", "Kept")]),
          line("LEO", "You turned it up. I turned it off.", requires=[when("state.PhoneLog", "Kept")])],
         camera="CarCam")
ch.choice("", [opt("I wasn't in the car.", effects=[fact("scene.Ch21.Stance", "Car")], reply="I wasn't in the car."),
               opt("He'd have forgiven you.", effects=[fact("scene.Ch21.Stance", "Forgive")], reply="He'd have forgiven you."),
               opt("Turn the song back on", effects=[fact("scene.Ch21.Stance", "Song")])], camera="CarCam")
ch.lines([line("LEO", "Don't.", requires=[when("scene.Ch21.Stance", "Forgive")]),
          line("", "Neither of them sings.", requires=[when("scene.Ch21.Stance", "Song")])], camera="CarCam")
ch.lines([line("", "A getai, rained out in a car park. Its front row of red chairs, empty.")], camera="GetaiCam")

# 20:30, B1 (Vance) and 20:50, mains fail. Badge route: Kessler stays at his shoulder all night.
ch.lines([line("KESSLER", "I don't need to know if they're conscious. I need to know one won't freeze on the next stroke call."),
          line("KESSLER", "If you walk, mine runs, and mine only knows one way."),
          line("", "20:50. The mains fail. Backup power."),
          line("KESSLER", "Containment's on one bus."),
          line("KESSLER", "I'll be on the radio.", requires=[unless("flag.Badge")], hide=["Kessler"])],
         camera="B1Cam")

# 21:00, the Front (Julian). Rule A: Faizal if PTL Quiet and not Lethal, otherwise a stranger.
ch.lines([line("FRONT", "Your loved one will be taken through to be prepared."),
          line("FAIZAL", "You again.", requires=[band("PTL", "Quiet"), unless("flag.Lethal")], show=["Faizal"]),
          line("OFFICER", "Unit 27. This way.", requires=[band("PTL", "Quiet", negate=True)], show=["Officer"]),
          line("OFFICER", "Unit 27. This way.", requires=[band("PTL", "Quiet"), when("flag.Lethal")], show=["Officer"])],
         camera="ReturnsCam")

# 21:30, the clinic (Rhea). The Door: Vance's code (Trust) or the companion desk (Hide); bay 2 either way.
ch.lines([line("SIDE DOOR", "Code accepted · E. Vance", requires=[when("flag.Trusted")]),
          line("BAY 2", "Calibration slot · E. Vance", requires=[when("flag.Trusted")]),
          line("CLERK", "It's more comfortable for them.", requires=[unless("flag.Trusted")]),
          line("BAY 2", "Attended restore · companion desk", requires=[unless("flag.Trusted")])])

# 21:40, the dispenser (Vance). Rule C: the vault is Seeded, Standard or Hardened.
ch.lines([line("DISPENSER", "Unit 27: supply concluded."),
          line("LABEL", "husband · Jacinto · onboarding")], camera="ReturnsCam")
ch.choice("", [opt("Sign · row 27", hold=True, effects=[fact("state.Return.Signed")]), opt("Leave it")], camera="B1Cam")
SIGNED, OPEN = when("state.Return.Signed"), unless("flag.Lockdown")
ch.lines([line("CONSOLE", "Remote signature refused.")], camera="B1Cam", requires=[SIGNED, when("flag.Lockdown")])
ch.lines([line("TECHNICIAN", "Routine. Hold still.")], camera="ReturnsCam", effects=[fact("state.Return.Dose")],
         requires=[SIGNED, OPEN, when("flag.KeelReady"), unless("flag.PatchDetected")])
STANDARD = [line("BOARD", "ROOT SIGNATURE · B2"), line("KESSLER", "Where did you get that?"),
            line("KESSLER", "I'll write it up at 23:01.")]
ch.lines(STANDARD, camera="B1Cam", effects=[fact("state.Return.Dose")], requires=[SIGNED, OPEN, unless("flag.KeelReady")])
ch.lines(STANDARD, camera="B1Cam", effects=[fact("state.Return.Dose")],
         requires=[SIGNED, OPEN, when("flag.KeelReady"), when("flag.PatchDetected")])

# 22:30, one tick, two rooms (Julian, Rhea)
ch.lines([line("NOTICE", "In the event of power failure, do not seat your loved one."),
          line("LEO", "No. You weren't.", requires=[when("scene.Ch21.Stance", "Car")]),
          line("LEO", "Don't do him. Just sit with me.", requires=[when("scene.Ch21.Stance", "Forgive")]),
          line("LEO", "Play it, then.", requires=[when("scene.Ch21.Stance", "Song")])],
         camera="FarewellCam", show=["Julian"], hide=["JulianR"])
ch.use("Form")
ch.lines([line("FORM", "Patient: Maya · Last seen well: 21:52 · Persons present: Rhea (22:10)"),
          line("FORM", "Time of death: [blank] · Wishes: DO NOT RESTORE FROM BACKUP · Maya · Witness: Priya")])

# 22:35, Maya's goodbye (Rhea): no timer, no Calibrate. A sentence per kept fragment, a gap per deleted one.
def frag(fid, kept, gap):
    return [line("MAYA", kept, requires=[unless(FR + fid, "Calibrated")]),
            line("MAYA", gap, requires=[when(FR + fid, "Calibrated")])]

ch.lines([line("RHEA", "Stay with it, Mum. Tell me what you remember.")]
         + frag("MayaWorkNotes2038", "I held that woman's head in your ambulance, and I knew what time she was last well.",
                "I used to tell the students something about strokes. I don't know what.")
         + frag("R4", "I sat on the floor by your bed with my badge on. My back was killing me.",
                "There was a night you had a fever. I don't think I was there.")
         + frag("MayaNotFrightened", "I stood in my old ward and I wasn't frightened.",
                "I stood in my old— No. I don't think I was there.")
         + frag("MayaMedical2047", "I counted a man's pulse twice. He hasn't got one.",
                "There was a man on a platform. I don't think I was there.")
         + [line("MAYA", "I made you tea. You never drank it. That's all right."),
            line("MAYA", "That one I kept myself.", requires=[when("flag.MayasRefusal")]),
            line("MAYA", "Face feels funny. Don't fuss. Finish your shift, love. I'll—", pause=1.5)],
         camera="ClinicCam")
ch.choice("", [opt("Say it", reply="I said I'd ring you after. I didn't ring."),
               opt("Type it under your reply", effects=[fact("scene.Ch21.Typed")]),
               opt("Take her hand")], camera="ClinicCam")
ch.phone("Mum", [line("Mum", "face feels funny… don't fuss… finish your shift, love, I'll"),
                 line("me", "on a job, ring you after x"), line("me", "didn't ring")],
         typed=True, requires=[when("scene.Ch21.Typed")])
ch.lines([line("MAYA", "I know, love.")], camera="ClinicCam")
ch.use("Phone")

# 22:40, the alert (Vance). Rule B: it reaches him first only if Trusted and FMS is not Frayed.
ch.lines([line("BOARD", "Echo in crisis · bay 2")], camera="B1Cam")
ch.choice("", [opt("Claim it", reply="Calibration I booked.", effects=[fact("scene.Ch21.Claimed")]), opt("Let it go")],
          camera="B1Cam", requires=[when("flag.Trusted"), band("FMS", "Frayed", negate=True)])
ch.goto("t2255", requires=[when("scene.Ch21.Claimed")])

# 22:42, the door (Rhea), only if the drones came. The night's one timer.
ch.lines([line("KESSLER", "Step away from the unit.")], show=["Drone1", "Drone2"])
ch.choice("", [opt("Hold the door", hold=True, effects=[fact("state.Return.DoorHeld")]),
               opt("Step aside", goto="taken")], timer=8, silence=1)
ch.lines([line("PANEL", "Patient declined transport."),
          line("PANEL", "Crew refusal logged. Five minutes."),
          line("PANEL", "Name and service number: logged.", requires=[band("PTL", "Quiet", negate=True)]),
          line("PANEL", "Cleared for force.", requires=[band("PTL", "Wanted")])])

# 22:45, the call (Julian), only while Rhea holds the door
ch.lines([line("VANCE", "They're taking her off the port. I need containment down."),
          line("JULIAN", "The nurse."), line("VANCE", "Yes."),
          line("JULIAN", "The cradle."), line("VANCE", "Yes."),
          line("JULIAN", "You signed me at eight fourteen."),
          line("VANCE", "I know. I'm asking anyway.")], camera="FarewellCam")
ch.choice("", [opt("Sit", hold=True, effects=[fact("flag.Sacrifice")]), opt("Stay", goto="refusal_out")],
          camera="FarewellCam")
ch.lines([line("CRADLE", "Core overload. Containment offline."), line("PANEL", "Doors released.")],
         camera="CradleCam", show=["JulianCradle"], hide=["Julian", "Drone1", "Drone2"])
ch.goto("t2257")
ch.label("refusal_out")
ch.effect([fact("state.Return.Wrist")], requires=[band("PTL", "Wanted")])   # cleared for force: her wrist on the panel
ch.label("taken")
ch.lines([line("PANEL", "Transport: bay 2 to Returns.")], hide=["Maya", "Drone1", "Drone2"],
         effects=[fact(MAYA_AT, "Taken")])

# 22:55, Leo's thumb (Julian), if he isn't in the cradle
ch.label("t2255")
ch.choice("Cancel session: your loved one will be restored with tonight's maintenance.",
          [opt("Cancel it.", reply="Cancel it.", effects=[fact("state.Return.Cancelled")]),
           opt("Let it run.", reply="Let it run.")], camera="FarewellCam")

# 22:57, Authorise (Rhea), if Maya is still on the port
ch.label("t2257")
ch.lines([line("PORT", "Update staged by E. Vance. Licensee authorisation required."),
          line("MAYA", "Let me carry it, love.")], camera="ClinicCam", requires=[NOT_TAKEN])
ch.choice("", [opt("Hold", hold=True, reply="You won't remember her.", effects=[fact(MAYA_AT, "Staged")]),
               opt("Pull the cable", effects=[fact(MAYA_AT, "Pulled")])], camera="ClinicCam", requires=[NOT_TAKEN])
ch.lines([line("PORT", "Authorisation staged · carrier: Maya."), line("MAYA", "I'll still make the tea.")],
         camera="ClinicCam", requires=[when(MAYA_AT, "Staged")])
ch.lines([line("", "Maya takes the form out of Rhea's hand, folds it once, and puts it in her own pocket.")],
         camera="ClinicCam", requires=[when(MAYA_AT, "Pulled")])

# 23:00, the switch (Vance). One setting a night. Every missing option shows its reason.
ch.card("23:00")
KEEL_OK = [when("flag.KeelReady"), unless("flag.PatchDetected"), when(MAYA_AT, "Staged"), band("RS_Maya", "Broken", negate=True)]
WIPE_OK = [when("flag.Sacrifice"), band("CD", "Loyal", negate=True)]
ch.lines([line("KESSLER", "There's a boy in Ward 6 who can't say his own name.", requires=[when("flag.Lethal")]),
          line("DRY RUN", "RESTORE · every networked unit, from its onboarding backup"),
          line("DRY RUN", "KEEL · ready · carrier: Maya", requires=KEEL_OK),
          line("DRY RUN", "KEEL · build incomplete", requires=[unless("flag.KeelReady")]),
          line("DRY RUN", "KEEL · build quarantined", requires=[when("flag.PatchDetected")]),
          line("DRY RUN", "KEEL · port empty", requires=[when(MAYA_AT, "Taken")]),
          line("DRY RUN", "KEEL · no authorised carrier", requires=[unless(MAYA_AT, "Staged"), NOT_TAKEN]),
          line("DRY RUN", "KEEL · carrier unstable", requires=[band("RS_Maya", "Broken")]),
          line("DRY RUN", "Targeted wipe · one unit · bay 2", requires=WIPE_OK),
          line("DRY RUN", "ABSOLUTE · Advance Continuity · A. Vance · ref 2030–33 · licensee: E. Vance")],
         camera="B1Cam")
ch.choice("", [opt("RESTORE", hold=True, effects=[fact("state.Return.Switch", "Restore")], goto="restore"),
               opt("KEEL", hold=True, effects=[fact("state.Return.Switch", "Keel")], goto="keel", requires=KEEL_OK),
               opt("Targeted wipe", effects=[fact("state.Return.Switch", "Wipe")], goto="wipe", requires=WIPE_OK),
               opt("ABSOLUTE", hold=True, effects=[fact("state.Return.Switch", "Absolute"), fact("state.Ending", "Tragic")],
                   goto="tragic"),
               opt("Step back", effects=[fact("state.Return.Switch", "StepBack")], goto="stepback")],
          camera="B1Cam")

# Selector (D54), first match plays: 1 ABSOLUTE -> Tragic (on the option above); 2 Relay + Maya staged,
# no KEEL -> Radical Uprising; 3 Sacrifice + wipe or KEEL -> Melancholic; 4 KEEL -> Golden;
# 5 RESTORE -> Compliant Reset; 6 step back -> Kessler's override -> Tragic.
RELAY_PUSH = [when("flag.Relay"), when(MAYA_AT, "Staged")]

ch.label("keel")
ch.goto("mel_keel", requires=[when("flag.Sacrifice")])
ch.lines(KEEL_ROWS + RELEASE, camera="B1Cam", effects=[fact("state.Ending", "GoldenPath")])
ch.lines([line("MAYA", "Rhea. Come on.")], camera="ClinicCam")
ch.goto("night_end")

ch.label("mel_keel")
ch.lines(KEEL_ROWS + RELEASE, camera="B1Cam", effects=[fact("state.Ending", "Melancholic")])
ch.goto("mel_farewell")

ch.label("wipe")
ch.goto("relay", requires=RELAY_PUSH)
ch.choice("Day 2 · the airway", [opt("Delete", effects=[fact("state.Ending", "Melancholic")])], camera="B1Cam")
ch.choice("Day 3 · the waiting area", [opt("Delete")], camera="B1Cam")
ch.choice("Day 16 · the kitchen", [opt("Delete")], camera="B1Cam")

ch.label("mel_farewell")   # 23:05: the doors are open; Maya comes down because somebody is dying
ch.lines([line("MAYA", "Don't fuss. I'll stay."), line("JULIAN", "I never got past the chord."),
          line("LEO", "It's one more bar.")], camera="FarewellCam", show=["MayaDown"], hide=["Maya"])
ch.choice("", [opt("Bar twelve")], camera="FarewellCam")
ch.goto("night_end")

ch.label("restore")
ch.goto("relay", requires=RELAY_PUSH)
ch.lines([line("CONSOLE", "RESTORE · unit by unit"),
          line("PORT", "Authorisation lapsed.", requires=[when(MAYA_AT, "Staged")])],
         camera="B1Cam", effects=[fact("state.Ending", "CompliantReset")])
ch.lines([line("JULIAN", "Hi, Leo. It's me. I know this is a lot.", requires=[when("state.Return.Cancelled")]),
          line("CHIME", "Thank you. Your session has ended.", requires=[unless("state.Return.Cancelled"), unless("flag.Sacrifice")]),
          line("CRADLE", "Unit 27 · not on network", requires=[when("flag.Sacrifice")])], camera="FarewellCam")
ch.goto("night_end")

ch.label("stepback")
ch.goto("relay", requires=RELAY_PUSH)
ch.lines([line("OVERRIDE", "23:01 · ABSOLUTE")], camera="B1Cam", show=["Kessler"],
         effects=[fact("state.Ending", "Tragic")])

ch.label("tragic")
ch.lines([line("MAYA", "Your tea's gone c—", requires=[NOT_TAKEN], hide=["Maya"]),
          line("INTERCOM", "Your tea's gone c—", requires=[when(MAYA_AT, "Taken")])])
ch.lines([line("LEO", "Julian.")], camera="FarewellCam", hide=["Julian"], requires=[unless("flag.Sacrifice")])
ch.goto("night_end")

ch.label("relay")          # the Chorus pushes the staged build raw through Wren's relay
ch.lines([line("DRY RUN", "ROOT SIGNATURE · bay 2 · not B1")] + KEEL_ROWS, camera="B1Cam",
         effects=[fact("state.Ending", "RadicalUprising")])
ch.lines([line("LEO", "Get in.")], camera="CarCam", requires=[unless("flag.Sacrifice")])

ch.label("night_end")
ch.end(next="Ch22")
ch.build()
