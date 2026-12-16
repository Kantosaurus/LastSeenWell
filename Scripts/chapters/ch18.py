import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Ch18 · Till He Comes. Rhea, then Julian, Day 23. Vault: Act III ("The platform"), characters/Julian.md,
# Resonance Score (Maya, Day 23: the follow-up, Aegis security in sight, record: medical, Keep +5 glitch),
# Resonance Triggers (Maya's Refusal; the Day 5 gap line moves here if Rhea is Frayed).
ch = Chapter("Ch18", "Chapter 18 · Till He Comes", pov="Rhea", ambience="street")

FRAG = "state.Fragment.MayaMedical2047"
NOT_PLAIN, PLAIN = [unless("state.Notice.Plain")], [when("state.Notice.Plain")]
# ponytail: the vault's Refusal threshold is RS 65; conditions only see band edges, so it fires from 70 (Flagged).
# Exact needs a numeric condition in the director.
REFUSES = [unless("flag.MayasRefusal"), band("RS_Maya", "Nominal", True), band("RS_Maya", "Anomalous", True)]

# ---- set 1: the follow-up clinic Aegis booked after Maya's review
ch.room("Clinic", 0, 1200, 700, 1700, floor="tile", walls="white", light="cold", place="aegis_clinic")   # moved 2 m clear of the platform
ch.prop("Desk", (50, 1250, 0), (250, 1330, 90), "white")
ch.prop("Chairs", (300, 1640, 0), (600, 1690, 45), "fabric")
ch.person("Nurse", (150, 1370), yaw=90, body="quinn")
ch.person("Guard", (650, 1280), yaw=180)
ch.person("Maya", (440, 1668), yaw=-90, body="quinn", pose="sit")   # on the waiting chairs
ch.thing("Seat", (370, 1620, 45), "Sit with her", size=(40, 40, 10), mat="fabric")
ch.camera("ClinicCam", (620, 1480, 170), look_at=(420, 1620, 120))

# ---- set 2: the continuity station platform under the Aegis building: an island platform 48 m long, the
# story's 6 m wide strip (y 0..600) between two tracks behind screen doors (the dresser's track=380, margin=10)
ch.room("Platform", 0, -460, 4800, 1070, h=420, floor="concrete", walls="concrete", light="cold", place="continuity_station")
for k, x in enumerate((400, 1100, 1550, 2700, 3700)):   # the platform's light rows: one ceiling lamp left 48 m of it black
    # (1550, not 1800: that one sat inside the escalator box) hung tubes 0.9 m under the 4.2 m ceiling, as a station's are: at 15 cd tucked 25 cm under it they lit the ceiling
    # white and left the floor at a third of a room's light (Rhea a silhouette at the help point)
    ch.lamp((x, 300, 330), kelvin=5200, intensity=40.0, radius=1200, name=f"PlatformRow{k}")
ch.prop("Edge", (0, 570, 0), (1800, 600, 2), "sodium")
ch.prop("HelpPoint", (470, 0, 0), (530, 10, 180), "metal")          # a free-standing help point now
ch.prop("Dock", (540, 0, 0), (620, 50, 120), "metal")
ch.prop("Drone", (553, 0, 120), (607, 50, 140), "dark")
ch.prop("Escalator", (1650, 250, 0), (2560, 355, 525), "metal")   # up through the ceiling to the concourse
ch.person("Julian", (900, 330), yaw=90)
ch.person("JulianDown", (900, 330), yaw=90, hidden=True, pose="floor")   # he goes down: he stood through "Kneel by him"
ch.person("MayaP", (835, 340), yaw=-10, hidden=True, body="quinn", pose="kneel")   # at his hip, off his legs (they run +y from 330)   # "She kneels anyway": she stood over him
ch.person("MayaUp", (835, 340), yaw=-10, hidden=True, body="quinn")                  # "Only now does she get up"
ch.person("LeoKneel", (968, 345), yaw=180, hidden=True, pose="kneel")              # "He kneels": he stayed by the escalator, 6 m off
ch.person("Staff", (1150, 250), yaw=180, hidden=True)
ch.thing("HelpCard", (500, 20, 140), "Read the card", size=(30, 2, 40), mat="paper")
ch.thing("Patient", (880, 280, 30), "Kneel by him", size=(30, 30, 10), mat="fabric")
ch.thing("Form", (1000, 260, 100), "Sign: Patient declined transport", size=(22, 30, 2), mat="paper")
ch.point("PlatformIn", (100, 300), yaw=0)
ch.camera("DockCam", (350, 200, 160), look_at=(540, 10, 140))
ch.camera("PlatformCam", (650, 520, 180), look_at=(900, 320, 60))
ch.camera("JulianEye", (1080, 470, 150), look_at=(875, 360, 105))   # a two-shot: at his eye (30 cm off him, 40 up) it was his own legs and Maya from below
ch.player((100, 1450), yaw=0)

# ---- her eye, life, dressing
ch.examine("ApptLetter", (540, 1665, 46), "Mum's appointment letter. Aegis booked it; the clinic's name is the small print.",
           size=(21, 30, 1))
ch.examine("StationSign", (1700, 214, 150), "The station sign. No line colour, no next stop.", size=(60, 4, 30), mat="white")
ch.examine("Poster", (3, 120, 140), "A poster: a family and their Echo, all smiling at something out of shot.",
           size=(2, 60, 80), mat="white")
dress(ch, "Clinic", "clinic", part="consult")  # a vaccination, not the waiting hall
dress(ch, "Platform", "mrt_platform", track=380, margin=10)
ch.walker("Commuter", [(650, 120), (1350, 120)], body="quinn", speed=120, pause=5)   # people step round him

# ---- beats: the follow-up, and Maya's Day 23 trigger
ch.card("Day 23 · 16:30 · The follow-up clinic")
ch.use("Seat")
ch.lines([line("NURSE", "Arm out for me, Maya. Which one?"), line("MAYA", "Left. Always the left.")], camera="ClinicCam")
ch.phone("Aegis · Licensee", [line("Aegis", "Fragment surfaced · [record: medical, 2047]"),
                              line("Aegis", "\"Vaccination, left arm. Next of kin: Rhea (daughter). Patient asks that her daughter is not rung at work.\"")])
ch.choice("Aegis security in sight.", [opt("Keep", goto="keep"),
                                       opt("Calibrate", goto="cal", requires=NOT_PLAIN),
                                       opt("Delete", goto="cal", requires=PLAIN)], aegis=True, camera="ClinicCam")
ch.label("cal")
ch.goto("refused", requires=REFUSES)
ch.lines([line("RHEA", "Mum. Look at me. Read me the clock."), line("MAYA", "(flat) Sixteen forty-one.")],
         camera="ClinicCam", effects=[metric("RS_Maya", -5), fact(FRAG, "Calibrated")])
ch.goto("platform")
ch.label("refused")
ch.lines([line("MAYA", "No, love. Not this one.", pause=1.5)], camera="ClinicCam",
         effects=[fact("flag.MayasRefusal"), fact("state.MayasRefusalFragment", "MayaMedical2047")])
ch.label("keep")      # a refusal falls through here: it resolves as Keep, without Rhea's coaching line
ch.lines([line("RHEA", "Stay with it. Tell me what you remember.", requires=[unless("state.MayasRefusalFragment", "MayaMedical2047")]),
          line("MAYA", "Don't ring Rhea. She's on shift."), line("MAYA", "Don't ring Rhea. She's on shift."),
          line("MAYA", "Don't ring Rhea. She's—"), line("GUARD", "(He straightens off the wall.)")],
         camera="ClinicCam", effects=[metric("RS_Maya", 5), fact(FRAG, "Kept")])
ch.effect([metric("FMS", -5)], requires=[when("flag.Trusted")])       # in public; the Day 16 damper halves it
ch.effect([metric("FMS", -10)], requires=[unless("flag.Trusted")])
ch.choice("", [opt("Hold her hand till it passes", effects=[metric("FMS", 5)]),
               opt("Ring Aegis support", effects=[fact("state.Day23.AegisSupport")])], camera="ClinicCam")

# ---- the platform, 17:20 (Rhea's half plays first)
ch.label("platform")
ch.teleport("PlatformIn", hide=["Maya", "Nurse", "Guard"])
ch.card("17:20 · The continuity station")
ch.lines([line("MAYA", "Rhea. That's the young man from the Front."),
          line("JULIAN", "(He goes down by the help point. People step round him.)", show=["JulianDown"], hide=["Julian"])],
         camera="PlatformCam",
         effects=[metric("PTL", 5), fact("scene.Ch18.Collapse")])
ch.use("HelpCard")
ch.lines([line("HELP POINT", "Echo in difficulty: Do not treat. Notify Returns.", pause=1.5)], camera="DockCam")
ch.lines([line("MAYA", "(She kneels anyway. Two fingers at his wrist.)", show=["MayaP"])], camera="PlatformCam")
ch.use("Patient")
ch.lines([line("STAFF", "Step back from it, please. There's a procedure.", show=["Staff"]),
          line("RHEA", "I'm a paramedic. He's my patient."),
          line("STAFF", "Then he's yours. You'll sign for him.")], camera="PlatformCam")
ch.use("Form", effects=[fact("scene.Ch18.DeclinedTransport")])
ch.lines([line("STAFF", "(He looks at the drone. He leaves it in its dock.)")], camera="DockCam")
# the Day 5 fever fragment's gap line lands here if Rhea is off work (Canon: Frayed and work)
ch.lines([line("RHEA", "You sat on the floor by my bed all night. With your badge on."),
          line("MAYA", "Did I?", pause=1.5), line("MAYA", "I don't think I was there.")], camera="PlatformCam",
         requires=[band("FMS", "Frayed"), when("state.Fragment.R4", "Calibrated")])

# ---- Julian's half (watched)
ch.card("Julian")
ch.lines([line("JULIAN", "You did that before.", pause=1.2), line("MAYA", "You're all right, love.", pause=1.5)],
         camera="JulianEye")
ch.lines([line("JULIAN", "(He copies the number from the back of his letter onto Rhea's glove, in biro.)"),
          line("JULIAN", "He's got something for her. Ask him what it costs.")], camera="JulianEye",
         effects=[fact("state.GloveNumber")])
ch.lines([line("LEO", "(Up the escalator, two steps at a time. He kneels.)", show=["LeoKneel"]),
          line("MAYA", "(Only now does she get up.)", show=["MayaUp"], hide=["MayaP"])], camera="PlatformCam")
ch.lines([line("MAYA", "(She watches the escalator until they're gone.)")], camera="PlatformCam", hide=["Julian", "JulianDown", "LeoKneel"])
ch.end(next="Ch19")
ch.build()
