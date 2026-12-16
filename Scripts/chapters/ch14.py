# Chapter 14 · The Notice (Act III, Days 16-19). Playable POV: Vance (he holds the bomb first, Day 16 15:00).
# The three kitchens, Julian's audit log and Rhea's Days 18-19 are watched scenes.
# Source: vault narrative/Act III - The Convergence.md, Part 1; Canon.md (the Notice); mechanics/Corporate Defiance.md.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

HIDE = [unless("flag.Trusted")]
TRUST = [when("flag.Trusted")]
PLAIN = when("state.Notice.Plain")

ch = Chapter("Ch14", "Chapter 14 · The Notice", pov="Vance", ambience="office")
ch.sky("night")

# Vance's lab, Aegis building
ch.room("Lab", 0, 0, 800, 600, light="cold", floor="carpet", walls="white", place="aegis_lab")
ch.window("Lab", "W", 200, 400, time="day")
ch.prop("Desk", (200, 440, 0), (600, 520, 74), "wood")
ch.prop("Monitor", (360, 490, 74), (460, 510, 130), "screen")
ch.thing("Retrieval", (500, 430, 76), "Read the retrieval order", size=(20, 28, 2), hidden=True)
ch.thing("Order", (410, 460, 76), "Read the board's order", size=(20, 28, 2))
ch.thing("Reading", (330, 430, 76), "Open Maya's reading", size=(30, 20, 2), mat="screen")
ch.thing("Draft", (250, 430, 76), "Open the Notice draft", size=(30, 20, 2), mat="screen")
ch.thing("Still", (560, 430, 76), "Lay the still beside row 27's photo", size=(20, 15, 2))
ch.person("Kessler", (680, 300), yaw=180, hidden=True, body="quinn")
ch.point("LabDesk", (450, 250), yaw=90)
ch.camera("LabCam", (720, 80, 175), look_at=(450, 380, 120))

# The clinic's side door (Trust only), 22:00
ch.ground("Lane", 0, -1500, 800, 0, mat="asphalt", place="aegis_lane")      # the clinic's side car park, 8 x 15 m
ch.prop("SideDoorFrame", (340, -30, 0), (460, -10, 220), "dark")
ch.prop("ClinicDoor", (350, -22, 0), (450, -12, 212), "metal")   # a steel leaf in the frame (it framed a bare lit wall)
ch.prop("Crate", (370, -180, 0), (430, -130, 76), "metal")
ch.lamp((400, -90, 250), kelvin=2200, intensity=6.0, name="SideLamp")
ch.motion("SideLampFlicker", "flicker", (400, -90, 255), light="SideLamp", rate=25)
ch.thing("Damper", (400, -200, 80), "Give her the damper", size=(14, 14, 20), mat="metal", shape="cylinder")
ch.person("MayaLane", (320, -120), yaw=270, hidden=True, body="quinn")
ch.person("RheaLane", (480, -120), yaw=270, hidden=True, body="quinn")
ch.point("SideDoor", (400, -450), yaw=90)
ch.camera("LaneCam", (650, -500, 170), look_at=(400, -150, 120))

# Rhea's kitchen (Priya's flat stands in for it if the van came)
ch.room("RheaKitchen", 900, 0, 1400, 420, light="warm", floor="tile", place="rhea_kitchen")     # as Ch13's kitchen, 5 x 4.2 m
ch.window("RheaKitchen", "N", 1100, 1300, time="day")
ch.prop("RheaTable", (1100, 200, 0), (1300, 320, 74), "wood")
ch.prop("Laptop", (1180, 230, 74), (1240, 270, 76), "screen")
ch.person("Maya", (1150, 360), yaw=270, body="quinn")
ch.person("Rhea", (1250, 130), yaw=90, body="quinn")
ch.camera("RheaCam", (1370, 400, 170), look_at=(1200, 250, 110))

# Leo's kitchen (an HDB kitchen with a small table, 4.2 x 4.5 m)
ch.room("LeoKitchen", 0, 700, 420, 1150, light="warm", floor="tile", place="leo_kitchen")
ch.window("LeoKitchen", "N", 120, 320, time="day")
ch.prop("LeoTable", (60, 830, 0), (300, 960, 74), "wood")
ch.prop("Fridge", (340, 1070, 0), (410, 1145, 180), "white")
ch.prop("FarewellCard", (334, 1090, 120), (340, 1120, 150), "paper")
ch.prop("Envelope", (200, 880, 74), (225, 895, 75), "paper")
ch.person("Leo", (110, 1030), yaw=270)
ch.person("Julian", (250, 1030), yaw=270)
ch.camera("LeoCam", (380, 730, 170), look_at=(180, 960, 110))

ch.player((400, 150), yaw=90)

# ---- things to look at; the places dressed ----
ch.examine("KeelNote", (466, 500, 100), "A sticky note on the monitor: KEEL. Nothing written under it yet.",
           size=(8, 1, 8))
ch.examine("VisitorPass", (215, 505, 76), "My St Anne's visitor pass, by the keyboard. Sundays.",
           size=(6, 9, 1), mat="white")
dress(ch, "Lab", "lab")
dress(ch, "Lane", "car_park")
dress(ch, "RheaKitchen", "hdb_kitchen")
dress(ch, "LeoKitchen", "hdb_kitchen", margin=15)   # 4.2 x 4.5 m with two people and a table: 60 cm left it bare

# ---- Day 16, 15:00: the retrieval (Hide only), the order, the defect report, the Notice ----
ch.card("Day 16 · 15:00")
ch.lines([line("SCREEN", "RETRIEVAL ORDER · unit 19 · Executive Security")], requires=HIDE, show=["Retrieval"])
ch.use("Retrieval", requires=HIDE)
ch.choice("", [opt("Sign", effects=[metric("CD", -10), metric("FMS", -5), fact("state.Retrieval", "Signed")]),
               opt("Stall", effects=[metric("CD", 5), fact("state.Retrieval", "Stalled")])], requires=HIDE)
ch.use("Order", effects=[fact("scene.Ch14.Order")])
ch.lines([line("SCREEN", "Key room sealed under Security custody. Two-person rule: D. Kessler."),
          line("SCREEN", "Entry: forced, key-room door.", requires=[when("state.Heist.Route", "Forced")]),
          line("SCREEN", "Entry: no force. Under review.", requires=[when("state.Heist.Route", "Badge")]),
          line("SCREEN", "One guard admitted to Ward 6.", requires=[when("flag.Lethal")]),
          line("SCREEN", "All batches paused pending Return Night."),
          line("SCREEN", "Return Night: RESTORE, every unit in Jacinto. Authorisation: the Architect's palm."),
          line("VANCE", "It was built so nobody could restore anyone without me.")])
ch.use("Reading")
ch.choice("Maya's Day 16 reading. It is true.",
          [opt("File it as it stands", effects=[metric("CD", -5), fact("state.DefectReport", "Filed")]),
           opt("Leave it unfiled")])
ch.use("Draft")
ch.lines([line("SCREEN", "Following a security incident, Return Night maintenance will include every unit in Jacinto."),
          line("SCREEN", "All units will be restored to their onboarding configuration: your loved one will be as you first welcomed them home."),
          line("SCREEN", "No action is required. Units with a Farewell Session booked for Return Night will not be restored.")])
ch.choice("Corporate Communications wants technical accuracy by 17:00.",
          [opt("Leave it", effects=[fact("state.Notice.Line", "Unchanged")]),
           opt("Add: “Memories formed after onboarding will not be kept.”",
               effects=[fact("state.Notice.Line", "Memories"), fact("state.Notice.Plain")]),
           opt("“Restored” to “reset”. Add: “This cannot be undone.”",
               effects=[fact("state.Notice.Line", "Reset"), fact("state.Notice.Plain")])])

# ---- 22:00, Trust only: the damper at the clinic's side door ----
ch.card("22:00 · The clinic's side door", requires=TRUST)
ch.teleport("SideDoor", requires=TRUST, show=["MayaLane", "RheaLane"])
ch.use("Damper", requires=TRUST, effects=[metric("CD", 10), fact("state.Damper"), fact("state.Bay2", "Vance")])
ch.lines([line("VANCE", "It's booked under my name. Bay two."),
          line("RHEA", "How long does it hold?"),
          line("VANCE", "About ten days.")], camera="LaneCam", requires=TRUST)
ch.teleport("LabDesk", hide=["MayaLane", "RheaLane"])

# ---- Day 17, 07:00: three kitchens ----
ch.card("Day 17 · 07:00")
ch.lines([line("LEO", "We're booked."),
          line("JULIAN", "“Following a security incident.”"),
          line("WREN (PHONE)", "That's you, that is."),
          line("WREN (PHONE)", "Key's no good to you without the fluid, love, and the fluid's in their basement.")],
         camera="LeoCam")
ch.lines([line("", "Priya's flat.", requires=[when("state.Retrieval", "Signed")]),
          line("MAYA", "“…as you first welcomed them home.”"),
          line("", "She folds it."),
          line("MAYA", "What did you tell them I was like?"),
          line("", "07:40. Two mugs. One is poured away.", requires=TRUST),
          line("", "07:40. No second mug.", requires=[when("state.Retrieval", "Signed")])],
         camera="RheaCam")
ch.phone("Aegis Returns", [line("Aegis Returns", "All retrievals suspended pending Return Night.")],
         camera="RheaCam", requires=[when("state.Retrieval", "Signed")])

# ---- Day 17, night: the audit log; the still ----
ch.card("Day 17 · 23:10")
ch.lines([line("SCREEN", "husband · Jacinto · Fidelity 28 · flag: confirm", hide=["Leo"]),
          line("SCREEN", "Approved: E. Vance, Day 3, 08:14."),
          line("JULIAN", "Eight fourteen. I was buttering Leo's toast."),
          line("", "He reads it twice. He puts the key in the envelope with the Day 1 letter.")],
         camera="LeoCam", effects=[fact("scene.Ch14.AuditRow")])
ch.use("Still", show=["Kessler"], effects=[fact("scene.Ch14.Still")])
ch.lines([line("KESSLER", "I want twenty-seven collected."),
          line("SCREEN", "Board: no retrieval. Unit 27 is booked. Returns collect at the session."),
          line("KESSLER", "So we wait."),
          line("KESSLER", "The board isn't sorry, Ethan. Every complaint on file, closed in one night.")],
         camera="LabCam")

# ---- Rhea, Days 18-19 ----
ch.card("Day 18")
ch.lines([line("SCREEN", "RETURN NIGHT · Farewell Sessions · Queue full", requires=[PLAIN]),
          line("SCREEN", "RETURN NIGHT · Farewell Sessions · One slot open", requires=[unless("state.Notice.Plain")]),
          line("MAYA", "That's not staying, love.", requires=[unless("state.Notice.Plain")]),
          line("", "Rhea closes the page.")], camera="RheaCam")
ch.card("Day 19")
ch.lines([line("RHEA", "How did you know about the bath?"),
          line("MAYA", "It's in the coroner's report, love.")], camera="RheaCam")
ch.end(next="Ch15")
ch.build()
