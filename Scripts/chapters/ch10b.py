# Chapter 10 · The Row, after the 08:14 batch (Floor0814). Vance, Days 12-14.
# Vault: narrative/Act II - The Intersection.md (Chapter 10, V4, fixed moves); mechanics/Corporate Defiance.md;
# design/gdd/synergy-mechanic.md (state.Keel.SessionDay<dd>; the Day 14 session is never caught).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch10b", "Chapter 10 · The Row", pov="Vance", ambience="office")

# Vance's lab. Door on the west wall, its lamp beside it (green: no alert locked his terminal these days).
ch.room("Lab", 0, 0, 800, 600, h=300, floor="concrete", walls="white", light="cold", place="aegis_lab")
ch.opening("Lab", "W", 250, 350)
ch.prop("DoorLamp", (2, 360, 200), (8, 380, 220), "green")
ch.prop("Desk", (300, 450, 0), (580, 540, 75), "wood")
ch.prop("Monitor", (380, 520, 75), (500, 530, 135), "screen")
ch.prop("SwitchConsole", (650, 100, 0), (780, 300, 95), "metal")
ch.prop("ConsoleScreen", (770, 140, 95), (778, 260, 155), "screen")

# Everything he does sits on the desk's front edge or the console's, in plain sight of where he stands.
ch.thing("Row27", (340, 462, 80), "Open row 27", size=(30, 20, 2), mat="screen")
ch.thing("Headphones", (400, 462, 80), "Play it again", size=(18, 18, 8), mat="dark")
ch.thing("AccessLog", (460, 462, 80), "Open the access log", size=(30, 20, 2), mat="screen")
ch.thing("KeelFile", (520, 462, 80), "Open a blank file", size=(30, 20, 2), mat="screen")
ch.thing("DryRun", (655, 200, 100), "Open the dry-run view", size=(4, 40, 20), mat="screen")

ch.camera("DeskCam", (250, 250, 170), look_at=(440, 500, 110))
ch.camera("ConsoleCam", (480, 120, 170), look_at=(770, 200, 125))
ch.player((430, 250), yaw=90)

# The door in the west wall, his desk lamp, and what lies about on his desk.
ch.door("LabDoor", (0, 250), width=100, yaw=90)
ch.lamp((540, 500, 110), kelvin=3000, intensity=2, radius=200, name="DeskLamp")
ch.switch("DeskLampSwitch", (565, 525, 76), ["DeskLamp"], verb="Switch the lamp")
ch.examine("CaseStudy", (320, 515, 75), "Kessler's case study, M-0419, printed out. A coffee ring across the photo.",
           size=(21, 30, 1))
ch.examine("StickyNote", (440, 517, 98), "A sticky note on the monitor: SUN · ST ANNE'S. As if he'd forget.",
           size=(8, 1, 8), mat="yellow")
dress(ch, "Lab", "lab", margin=20)   # 60 cm off the cameras kept every bench out: it read as an office

# Day 12: row 27 again (fixed move, CD +5). The player now knows that Vance knows.
ch.card("Day 12 · 19:40")
ch.use("Row27")
ch.lines([line("ROW 27", "husband · Jacinto · Fidelity 28 · flag: confirm"),
          line("ROW 27", "Deceased: no musical training on record."),
          line("ROW 27", "[motor log · piano · twelve bars]", pause=2.0)], camera="DeskCam")
ch.use("Headphones", effects=[metric("CD", 5), fact("scene.Ch10b.Row27Twice")])
ch.lines([line("ROW 27", "[motor log · piano · twelve bars]", pause=2.0),
          line("ROW 27", "[it stops on the same chord]", pause=1.5)], camera="DeskCam")

# Day 13: 0412's denied swipes. Choice V4: report (CD -5) or let them sit (CD +5).
ch.card("Day 13 · 08:50")
ch.use("AccessLog")
ch.lines([line("ACCESS LOG", "L2 · key room · badge 0412 (agency) · Day 11, 03:00 · denied"),
          line("ACCESS LOG", "L2 · key room · badge 0412 (agency) · Day 12, 03:00 · denied")], camera="DeskCam")
ch.choice("", [opt("Report them", effects=[metric("CD", -5), fact("state.Swipes", "Reported")], goto="reported"),
               opt("Let them sit", effects=[metric("CD", 5), fact("state.Swipes", "LetSit")])], camera="DeskCam")
ch.goto("keel")
ch.label("reported")
ch.lines([line("SECURITY", "Ticket opened · L2 key room · badge 0412 · priority: routine · unassigned")], camera="DeskCam")

# Day 14, Sunday: Keel, session 1 (fixed move, CD +5). Never caught: there is nothing in it yet.
ch.label("keel")
ch.card("Day 14 · Sunday · 18:10")
ch.use("KeelFile", effects=[fact("state.Keel.SessionDay14"), metric("CD", 5)])
ch.lines([line("FILE", "Keel"),
          line("FILE", "design ref: unit 19 (M-0419)", pause=1.5)], camera="DeskCam")
ch.use("DryRun")
ch.lines([line("DRY RUN", "Slot 1 · RESTORE"),
          line("DRY RUN", "Slot 2 · ABSOLUTE"),
          line("DRY RUN", "Slot 3 · KEEL · build incomplete", pause=1.5)], camera="ConsoleCam")
# If Maya was purged on Day 10, the tea came back by Day 14 and opened an anomaly review.
ch.lines([line("FILE", "drift relearned (tea), Day 14 · anomaly review open · to close before next batch", pause=1.5)],
         camera="DeskCam", requires=[when("state.Row19", "Purged")])
# If he deferred, the deferral obliged a field visit within seven days.
ch.lines([line("CALENDAR", "Field visit · unit 19 · due Day 17", pause=1.2)],
         camera="DeskCam", requires=[when("state.Row19", "Deferred")])
ch.lines([line("CALENDAR", "Next batch · Day 17 · 08:14", pause=1.5)], camera="DeskCam")
ch.end(next="Kitchen0740")
ch.build()
