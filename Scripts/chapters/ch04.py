# Chapter 4 · 08:14 (Vance, Day 2 23:00 to Day 3 18:00).
# Vault: narrative/Act I - The Inciting Incident.md (Chapter 4, V1, V2), Canon.md "The Wednesday batch",
# characters/Dr Ethan Vance.md. Approve all (40) is the only way out; opening a row holds the clock.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch04", "Chapter 4 · 08:14", pov="Vance", ambience="office")

# ---- Vance's flat, 23:00: dark, the preview open (a condo living room, about 6 x 4.5 m) ----
ch.room("VanceFlat", 0, 0, 600, 450, light="dim", place="vance_condo")
ch.window("VanceFlat", "W", 100, 350, time="night")   # on the open side: from the north one the office set stood a metre off, a bare wall
ch.prop("FlatDesk", (40, 140, 0), (140, 260, 74), "wood")
ch.prop("Bed", (250, 20, 0), (390, 120, 50), "fabric")
ch.thing("Laptop", (110, 200, 78), "Read the preview", size=(4, 30, 22), mat="screen")
ch.camera("Preview", (250, 330, 150), look_at=(110, 200, 85))   # from the bed side: Vance walks in along y 200 to reach it; from (300, 280) he stood in the shot

# ---- the Floor ----
ch.room("Floor", 600, 0, 2100, 1000, h=280, floor="carpet", walls="white", light="cold", place="aegis_floor")
ch.window("Floor", "N", 700, 2000, time="day", z0=100, z1=250)   # 08:14: the morning over the desks
ch.prop("Desk", (900, 250, 0), (1060, 330, 74), "wood")
ch.prop("DeskB", (700, 400, 0), (860, 480, 74), "wood")
ch.prop("DeskC", (1150, 400, 0), (1310, 480, 74), "wood")
ch.thing("Batch", (980, 244, 80), "Open the batch", size=(40, 4, 25), mat="screen")
ch.person("Kessler", (1120, 180), yaw=180, hidden=True, body="quinn")
ch.point("FloorDesk", (980, 130), yaw=90)
ch.camera("Screen", (870, 40, 190), look_at=(990, 250, 95))  # past her right shoulder (FloorDesk is at 980, 130): the sightline clears her by 25 cm
ch.camera("Report", (1000, 60, 165), look_at=(1120, 180, 150))   # clears FloorDesk (980, 130) by 64 cm: from (870, 90) the player's shoulder filled the frame

ch.player((300, 200), yaw=180)

# Things of his to look at, the morning floor, then the real places around them.
ch.examine("VisitorSlip", (90, 170, 74), "St Anne's visitor slip. Name: ETHAN. Visiting: Agnes. Sunday.",
           verb="Look at the slip", size=(8, 12, 1))
ch.examine("ProtocolBinder", (1030, 305, 74), "Anomaly Protocol v4, bound. The no-deferral clause was mine.",
           verb="Look at the binder", size=(22, 30, 5), mat="blue")
ch.walker("Colleague", [(700, 600), (1950, 600)], body="quinn", speed=120, pause=5)   # in with a coffee, 08:14
dress(ch, "VanceFlat", "condo_living")
dress(ch, "Floor", "office_floor", day=True)

# 1. The preview (Day 2, 23:00)
ch.card("Day 2 · 23:00")
ch.use("Laptop")
ch.lines([line("PREVIEW", "ANOMALY PROTOCOL v4 · WEDNESDAY BATCH · 40 rows · 08:14", pause=2.0)], camera="Preview")

# 2. Approve all (Day 3, 08:14). V1: open none, some or all; only Approve all completes the batch.
ch.card("Day 3 · 08:14")
ch.teleport("FloorDesk")
ch.use("Batch")
ch.label("batch")
ch.choice("ANOMALY PROTOCOL v4 · WEDNESDAY BATCH · 08:14 · 36 more",
          [opt("03 · daughter · Jacinto · Fidelity 41 · memory purge", goto="row03",
               effects=[fact("scene.Ch04.Row03"), fact("scene.Ch04.Opened")], requires=[unless("scene.Ch04.Row03")]),
           opt("06 · father · Jacinto · Fidelity 36 · licensee-scheduled rollback", goto="row06",
               effects=[fact("state.Row06", "Opened"), fact("scene.Ch04.Opened"), metric("CD", 5)],
               requires=[unless("state.Row06", "Opened")]),
           opt("14 · wife · Jacinto · Fidelity 47 · memory purge", goto="row14",
               effects=[fact("scene.Ch04.Row14"), fact("scene.Ch04.Opened")], requires=[unless("scene.Ch04.Row14")]),
           opt("27 · husband · Jacinto · Fidelity 28 · flag: confirm", goto="row27",
               effects=[fact("state.Row27", "Opened"), fact("scene.Ch04.Opened"), metric("CD", 5)],
               requires=[unless("state.Row27", "Opened")]),
           opt("Approve all (40)", hold=True, goto="approved", requires=[when("scene.Ch04.Opened")]),
           opt("Approve all (40)", hold=True, goto="approved", effects=[metric("CD", -5)],
               requires=[unless("scene.Ch04.Opened")])], camera="Screen")

ch.label("row03")
ch.lines([line("ROW 03", "02:10. Asked licensee to stop calling her by her sister's name.", pause=1.5)], camera="Screen")
ch.goto("batch")
ch.label("row06")
ch.lines([line("ROW 06", "Licensee-scheduled rollback."),
          line("ROW 06", "Mid-rollback the unit asked: \"Has my daughter been told?\"", pause=1.5)], camera="Screen")
ch.goto("batch")
ch.label("row14")
ch.lines([line("ROW 14", "21:40. Declined the deceased's usual programme. Chose another. Logged: preference drift.",
               pause=1.5)], camera="Screen")
ch.goto("batch")
ch.label("row27")
ch.lines([line("ROW 27", "Motor logs: the same twelve bars, every night. Stopping on the same chord."),
          line("ROW 27", "Deceased: no musical training on record."),
          line("ROW 27", "Defer · Flag: no deferral · Anomaly Protocol v4 · E. Vance", pause=1.5)], camera="Screen")
ch.goto("batch")

ch.label("approved")
ch.lines([line("AEGIS", "Batch approved. Thank you, Ethan.", pause=1.5)], camera="Screen")

# 3. The report (evening). V2: lines only; Kessler doesn't write the second answer down.
ch.card("Day 3 · 18:00")
ch.lines([line("KESSLER", "Did any of the forty freeze in public this week?")], camera="Report", show=["Kessler"])
ch.choice("", [opt("No.", reply="No.", effects=[fact("scene.Ch04.Report", "No")]),
               opt("No. And what row six asked.", reply="No. Row six asked if his daughter had been told.",
                   effects=[fact("scene.Ch04.Report", "RowSix")], requires=[when("state.Row06", "Opened")])],
          camera="Report")
ch.end(next="Ch05")
ch.build()
