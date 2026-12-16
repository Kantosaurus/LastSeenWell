import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Chapter 22 · Day Thirty. One epilogue per ending (state.Ending, set in Ch21), each closing on Rhea's
# phone. Sources (vault): narrative/The Climax.md "How each ending closes", endings/*.md (final message
# screens, Day 30, epilogue tables). Vance's coda at St Anne's plays before Rhea's final image in every
# ending except The Compliant Reset.

ch = Chapter("Ch22", "Chapter 22 · Day Thirty", pov="Rhea", ambience="kitchen", music="mus_title")  # the endings close on the title's piece
ch.sky("day")

SW, CANCELLED = "state.Return.Switch", when("state.Return.Cancelled")
MUM_MSG = line("Mum", "face feels funny… don't fuss… finish your shift, love, I'll")
REPLY = line("me", "on a job, ring you after x · Delivered")

# ---------------- sets ----------------
# Rhea's kitchen (the player)
ch.room("Kitchen", 0, 0, 500, 400, walls="paint", floor="tile", light="warm", place="rhea_kitchen")
ch.window("Kitchen", "W", 110, 310, time="day")   # west, onto the city: north is the Office set, so it was a blank panel
ch.prop("Table", (200, 150, 0), (320, 250, 74), "wood")
ch.prop("Drawer", (420, 20, 0), (490, 80, 80), "wood")
ch.prop("Sink", (60, 0, 0), (400, 60, 90), "white")        # her kitchen as Ch13's: the counter and sink along the south wall
ch.prop("KitchenFridge", (430, 325, 0), (495, 395, 180), "white")  # the dresser found no room past her, the drawer and Mum's spot
ch.thing("Mug", (230, 200, 76), "Drink your tea", size=(9, 9, 10), mat="white", shape="cylinder")
ch.thing("SecondMug", (290, 200, 76), "Pour it away", size=(9, 9, 10), mat="white", shape="cylinder")
ch.thing("Phone", (260, 165, 76), "Open Mum's thread", size=(8, 15, 1), mat="screen")
ch.thing("DrawerGlow", (455, 50, 81), "", size=(8, 15, 1), mat="screen", enabled=False, hidden=True)
ch.person("Maya", (380, 200), yaw=180, body="quinn", hidden=True)
ch.camera("DrawerCam", (380, 170, 150), look_at=(455, 50, 80))
ch.player((100, 200), yaw=0)

# Leo's front room
ch.room("FrontRoom", 600, 0, 1100, 400, walls="paint", floor="floor", light="warm", place="leo_living")
ch.prop("Piano", (650, 300, 0), (850, 370, 100), "dark")
ch.prop("Fridge", (1030, 20, 0), (1090, 90, 180), "white")
ch.prop("Sofa", (606, 30, 0), (696, 230, 85), "fabric")        # along the west wall, behind Leo in FrontCam
ch.person("Leo", (750, 260), yaw=90)
ch.person("Julian", (860, 200), yaw=180, hidden=True)
ch.camera("FrontCam", (1000, 150, 170), look_at=(760, 280, 120))

# B1, Day 31 (Vance)
ch.room("Office", 0, 500, 500, 900, walls="concrete", floor="concrete", light="dim", place="aegis_b1")
ch.prop("Console", (150, 780, 0), (350, 850, 95), "metal")
ch.prop("Screen", (150, 860, 100), (350, 870, 200), "screen")
for k, (lo, hi) in enumerate((((5, 560), (65, 660)), ((5, 680), (65, 780)), ((430, 780), (495, 880)))):
    ch.prop(f"Rack{'ABC'[k]}", (*lo, 0), (*hi, 205), "dark")          # B1's racks, as in Ch21
ch.person("Vance", (250, 700), yaw=90)
ch.camera("OfficeCam", (420, 560, 180), look_at=(250, 800, 130))

# St Anne's, a Sunday (Vance and Agnes)
ch.ground("StAnnes", 600, 500, 1400, 1100, mat="concrete", place="st_annes_dropoff")
ch.prop("Bench", (900, 750, 0), (1100, 800, 45), "wood")
ch.person("Agnes", (950, 775), yaw=-90, body="quinn", pose="sit")
ch.person("VanceSA", (1050, 775), yaw=-90, pose="sit")
ch.camera("StAnnesCam", (1000, 550, 160), look_at=(1000, 775, 110))

# The columbarium (gate, niches)
ch.ground("Columbarium", 1500, 0, 2500, 1100, mat="concrete", place="columbarium")
ch.prop("NicheWall", (1900, 900, 0), (2400, 960, 250), "white")
ch.prop("Gate", (1550, 400, 0), (1570, 700, 220), "metal")
ch.thing("Niche", (2150, 895, 140), "Stand at your mother's niche", size=(30, 4, 30), mat="paper")
ch.person("LeoGate", (1650, 600), yaw=0)
ch.person("JulianGate", (1650, 500), yaw=0, pose="hold")
ch.point("NicheSpot", (2150, 500), yaw=90)
ch.camera("GateCam", (1850, 550, 170), look_at=(1650, 550, 130))

# ---------------- her eye, life, dressing ----------------
# St Anne's is a care home [B4], but this is its open-air bench: no outdoor kind fits, so a Sunday visitor only.
ch.prop("Stool", (150, 300, 0), (190, 340, 45), "wood")
ch.examine("Cardigan", (170, 320, 45), "Mum's cardigan on the stool, one button hanging by a thread.", size=(30, 25, 8), mat="fabric")
ch.examine("Boots", (60, 360, 0), "My boots by the wall, still laced from the last shift.", size=(35, 30, 15), mat="dark")
dress(ch, "Kitchen", "hdb_kitchen", margin=15)
dress(ch, "FrontRoom", "hdb_living", margin=15)
dress(ch, "Office", "bare")  # B1 again, the control room
dress(ch, "Columbarium", "columbarium")
dress(ch, "StAnnes", "car_park")  # the home's drop-off again: a car idling, birds on the kerb
ch.walker("Visitor", [(700, 1000), (1300, 1000)], body="quinn", speed=100, pause=8)


def coda(card="Sunday · St Anne's"):
    ch.card(card)
    ch.lines([line("AGNES", "Francis.", requires=[unless(SW, "StepBack")]),
              line("VANCE", "Yes, Ma. It's me.", requires=[unless(SW, "StepBack")]),
              line("AGNES", "Francis?", requires=[when(SW, "StepBack")]),
              line("VANCE", "It's Ethan, Ma.", requires=[when(SW, "StepBack")])], camera="StAnnesCam")


# ---------------- Day 30: costs, never access ----------------
ch.card("Day 30")
ch.lines([line("NEWS", "Executive Security is granted emergency powers.")], requires=[band("PTL", "Wanted")])
ch.lines([line("POLICE", "Crew refusal, bay 2, logged under your name. You're being charged."),
          line("CLINIC", "Fracture, left wrist.", requires=[when("state.Return.Wrist")])],
         requires=[when("state.Return.DoorHeld"), band("PTL", "Quiet", negate=True)])
ch.lines([line("SERVICE", "Suspension continues.")], requires=[when("flag.Theft")])

for e in ("RadicalUprising", "Melancholic", "CompliantReset", "Tragic", "GoldenPath"):
    ch.goto(e, requires=[when("state.Ending", e)])

# ---------------- The Golden Path ----------------
ch.label("GoldenPath")
ch.card("Day 30 · the columbarium gate", requires=[unless("flag.Lethal")])
ch.card("Day 30 · outside the police station", requires=[when("flag.Lethal")])
ch.lines([line("LEO", "I cancelled it. You told me to.", requires=[CANCELLED]),
          line("JULIAN", "Take as long as you want. I'll wait.")], camera="GateCam")
ch.choice("Day 30 · evening · bar twelve", [opt("Play it through")], camera="FrontCam", show=["Julian"])
coda()
ch.card("Her first night shift back · 07:12")
ch.phone("Maya", [line("Maya", "Kettle's on."), line("me", "Home.")], typed=True)
ch.use("Mug", show=["Maya"])
ch.phone("Chats", [line("Maya", "Home. · Read 07:41"), REPLY])
ch.end(next=None)

# ---------------- Radical Uprising ----------------
ch.label("RadicalUprising")
ch.card("Day 30 · 07:40")
ch.lines([line("MAYA", "They're saying there are Echoes out there failing, and nobody who knows what a failing one looks like."),
          line("RHEA", "You don't know either. Not now."),
          line("MAYA", "No. I'll learn.")], show=["Maya"])
coda("Sunday · St Anne's · a false name in the visitors' book")
ch.card("Day 33 · 07:40")
ch.use("SecondMug", hide=["Maya"])
ch.phone("Maya", [line("Maya", "It's Maya. I'm safe. They need a nurse out here and I want to be one. "
                               "I'm not coming back yet. You can stop pouring it away.")])
ch.phone("Chats", [line("Maya", "It's Maya. I'm safe…"), REPLY])
ch.end(next=None)

# ---------------- The Melancholic Ending ----------------
ch.label("Melancholic")
ch.lines([line("AEGIS", "Farewell Session completed. We're sorry for your loss.")], camera="FrontCam")
coda()
ch.card("Home", requires=[when(SW, "Wipe")])
ch.use("Phone", show=["Maya"], requires=[when(SW, "Wipe")])
ch.phone("Mum", [MUM_MSG, REPLY], requires=[when(SW, "Wipe")])
ch.card("00:40", requires=[when(SW, "Keel")])
ch.use("Phone", requires=[when(SW, "Keel")])
ch.phone("Maya", [line("Maya", "Still with Leo.")], requires=[when(SW, "Keel")])
ch.end(next=None)

# ---------------- The Compliant Reset ----------------
ch.label("CompliantReset")
ch.lines([line("JULIAN", "One of your pupils'?")], camera="FrontCam", show=["Julian"], requires=[CANCELLED])
ch.card("Day 31 · 08:14")
ch.lines([line("CONSOLE", "Wednesday · batch review"), line("CONSOLE", "Approve all")], camera="OfficeCam")
ch.card("Weeks later · 21:45")
ch.use("Phone", show=["Maya"])
ch.phone("Mum", [MUM_MSG, REPLY])
ch.lines([line("MAYA", "What are you reading, love?"), line("RHEA", "Nothing, Mum.")])
ch.end(next=None)

# ---------------- The Tragic Ending ----------------
ch.label("Tragic")
ch.lines([line("AEGIS", "Your cancellation was received at 22:55.")], camera="FrontCam", requires=[CANCELLED])
ch.lines([line("OFFICER", "Accessory to domestic terrorism. You'll need to come with us.")], camera="FrontCam",
         requires=[when("flag.Lethal")])
ch.card("Day 30 · the columbarium")
ch.teleport("NicheSpot")
ch.use("Niche")
coda()
ch.phone("Mum", [MUM_MSG, REPLY, line("me", "I read it at ten past ten. · Delivered")], typed=True)
ch.lines([line("", "Mum · 1 new message", show=["DrawerGlow"], pause=2.0),
          line("", "·", hide=["DrawerGlow"])], camera="DrawerCam")
ch.end(next=None)
ch.build()
