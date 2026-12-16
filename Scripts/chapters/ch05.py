# Chapter 5 · The Front (Julian, braided with Rhea; Day 3, 15:00).
# Vault: narrative/Act I - The Inciting Incident.md (Chapter 5, J3, J3b), mechanics/Resonance Triggers.md
# "Example script: Julian, Day 3"; GDD small-hands-interactions.md (count_pulse, 15 s). Maya counts; the
# player holds still for the count. Rhea's chair is a watched scene; the calibration bill is FMS -5 in every run.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch05", "Chapter 5 · The Front", pov="Julian", ambience="office")

ch.room("Front", 0, 0, 1600, 700, h=280, floor="tile", walls="white", light="cold", place="aegis_front")
ch.prop("TicketMachine", (520, 0, 0), (580, 60, 110), "metal")
ch.prop("Seats", (150, 150, 0), (400, 200, 45), "fabric")
ch.prop("AppealDesk", (400, 560, 0), (700, 640, 105), "wood")
# the glass wall is its frame only: the kit's "glass" is an opaque dark mirror, so a pane hid the lit racks and the
# end shot ("Every first day, kept safe.") was a black screen
for n, (lo, hi) in enumerate((((750, 640, 0), (756, 650, 240)), ((994, 640, 0), (1000, 650, 240)),
                              ((750, 640, 232), (1000, 650, 240)), ((750, 640, 0), (1000, 650, 6)))):
    ch.prop(f"GlassFrame{n}", lo, hi, "metal")
ch.prop("Backups", (760, 655, 0), (990, 700, 200), "metal")   # server racks behind the glass, their LEDs lit (sets_a story_parts)
ch.lamp((875, 672, 215), kelvin=8000, intensity=4.0, radius=220, name="BackupsLight")
ch.prop("Lift", (0, 380, 0), (12, 500, 220), "metal")
ch.thing("Ticket", (550, 68, 100), "Take a queue number", size=(20, 8, 20), mat="paper")
ch.thing("WallCard", (400, 2, 150), "Read the card", size=(30, 2, 20), mat="paper")
ch.thing("Letter", (550, 580, 106), "Show the letter", size=(28, 20, 1), mat="paper")
ch.thing("Seat", (580, 190, 22), "Sit down", size=(45, 45, 45), mat="fabric")
ch.thing("Wrist", (650, 195, 90), "Keep still", size=(10, 10, 10), mat="skin", hold=15.0, hidden=True)
ch.person("Clerk", (550, 670), yaw=-90, body="quinn", pose="hold")
ch.person("Guard", (40, 440), yaw=0)
ch.person("GuardUp", (40, 440), yaw=-30, hidden=True)
ch.person("Maya", (720, 190), yaw=180, body="quinn")
ch.person("Rhea", (850, 300), yaw=200, body="quinn")
ch.camera("DeskCam", (480, 380, 175), look_at=(550, 660, 150))
ch.camera("Grab", (620, 360, 150), look_at=(680, 190, 100))
ch.camera("GuardCam", (250, 330, 170), look_at=(40, 440, 150))
ch.camera("RheaChair", (910, 280, 160), look_at=(710, 195, 125))   # past her shoulder to Maya (was through her head)
ch.camera("Glass", (860, 420, 160), look_at=(875, 660, 140))

ch.player((550, 260), yaw=-90)

# Things of the Front's to look at, then the real service hall around them.
ch.examine("LeafletRack", (360, 600, 0), "Farewell leaflets in a rack by the desk. The same sitting room on every cover.",
           verb="Look at the leaflets", size=(30, 20, 120))
ch.examine("CalibrationSign", (6, 545, 100), "A sign for Calibrations. Please keep your loved one with you.",
           verb="Read the sign", size=(2, 30, 40))
dress(ch, "Front", "front_counter")

# 1. The appeal desk
ch.card("Day 3 · 15:00 · The Front")
ch.use("Ticket")
ch.use("WallCard")
ch.lines([line("CARD", "On backup power, do not seat your loved one in a Farewell cradle.", pause=1.5)])
ch.use("Letter")
ch.lines([line("CLERK", "The review was completed this morning at 08:14. The flag is final."),
          line("CLERK", "Many families find it helps.")], camera="DeskCam")

# 2. The wrist: the grab comes before the prompt; the reflex is his
ch.use("Seat")
ch.lines([line("MAYA", "Somebody ring Rhea. She's on shift."),
          line("MAYA", "Somebody ring Rhea. She's on shift."),
          line("[family interview: Leo]", "He hated hospitals. In waiting rooms he'd hold my hand and pretend it was for me.",
               pause=1.5)], camera="Grab")
ch.use("Wrist", show=["Wrist"])
ch.lines([line("MAYA", "You're all right, love.")], camera="Grab")
# J3b: lines only; however he puts it, she hears that he is frightened
ch.choice("", [opt("I'm frightened.", effects=[fact("scene.Ch05.ToldMaya", "Frightened")]),
               opt("They've booked me a room.", effects=[fact("scene.Ch05.ToldMaya", "Room")]),
               opt("Say nothing", effects=[fact("scene.Ch05.ToldMaya", "Silent")])], camera="Grab")
# J3: hazard marker (Aegis security in sight), timed; a timeout is Calibrate
ch.choice("[family interview: Leo] He hated hospitals. In waiting rooms he'd hold my hand and pretend it was for me.",
          [opt("Keep", effects=[metric("RS_Julian", 5), metric("PTL", 5), fact("state.Fragment.LeoWaitingRooms", "Kept")]),
           opt("Calibrate", effects=[metric("RS_Julian", -5), fact("state.Fragment.LeoWaitingRooms", "Calibrated")])],
          timer=8, silence=1, aegis=True)
ch.lines([line("CLERK", "Forty-one.", pause=2.0)], camera="GuardCam", show=["GuardUp"], hide=["Guard"],
         requires=[when("state.Fragment.LeoWaitingRooms", "Kept")])
ch.lines([line("CLERK", "Forty-one.", pause=2.0)], camera="DeskCam",
         requires=[when("state.Fragment.LeoWaitingRooms", "Calibrated")])

# 3. Rhea's chair: the same minute again. No choice. The uninsured calibration, fixed FMS -5.
ch.card("Day 3 · 15:00 · Rhea")
ch.lines([line("RHEA'S PHONE", "Aegis Licensee · Calibration (uninsured) · Paid"),
          line("MAYA", "…eleven. Twelve. Thirteen.")], camera="RheaChair",
         effects=[metric("FMS", -5), fact("scene.Ch05.CalibrationPaid")])
ch.lines([line("GLASS WALL", "Every first day, kept safe."),
          line("GLASS WALL", "mother · Jacinto · onboarding", pause=2.0)], camera="Glass")
ch.end(next="Ch06")
ch.build()
