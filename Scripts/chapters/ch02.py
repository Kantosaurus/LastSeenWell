# Chapter 2 · The Booking (Julian, Day 2). Vault: narrative/Act I - The Inciting Incident.md (Ch2 scenes 1-3, choice J2),
# characters/Leo.md and Julian.md (Mrs Tan on speaker; the run).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch02", "Chapter 2 · The Booking", pov="Julian", ambience="street")
ch.sky("night")

# The Front: Aegis's reception, where Leo books the Farewell Session.
ch.room("Front", 0, 0, 1600, 700, floor="tile", walls="white", light="cold", place="aegis_front")
ch.prop("Desk", (300, 450, 0), (600, 520, 105), "white")
ch.prop("Seats", (100, 150, 0), (300, 200, 45), "fabric")
ch.person("Receptionist", (450, 560), yaw=-90, body="quinn")
ch.person("LeoFront", (340, 400), yaw=70)
ch.thing("Screen", (450, 470, 115), "Look at the booking", size=(40, 4, 22), mat="screen")
ch.camera("DeskCam", (250, 260, 165), look_at=(450, 540, 150))

# Leo's kitchen: the fridge.
ch.room("Kitchen", 0, 1000, 500, 1350, floor="tile", light="warm", place="leo_kitchen")
ch.window("Kitchen", "E", 1100, 1300, time="night", open=True)   # the estate at night behind Leo (the Path set lies 23 m out: open anyway)
ch.prop("Fridge", (20, 1240, 0), (90, 1330, 185), "white")
ch.prop("Table", (180, 1030, 0), (380, 1130, 74), "wood")
ch.prop("FruitBowl", (300, 1060, 74), (340, 1100, 92), "white", shape="cylinder")
ch.person("LeoHome", (300, 1180), yaw=160)
ch.thing("FarewellCard", (93, 1285, 140), "Read the card", size=(2, 15, 20), mat="paper")
ch.point("Home", (300, 1285), yaw=180)
ch.camera("KitchenCam", (60, 1150, 165), look_at=(300, 1200, 150))

# The void deck under the block: the estate's metal burner, neighbours feeding it paper money.
ch.ground("VoidDeck", 1800, 0, 2800, 1000, mat="concrete", place="leo_voiddeck")   # the Block slab over it is laid after the dressing
ch.prop("Pillar1", (2580, 40, 0), (2630, 90, 330), "concrete")
ch.prop("Pillar2", (2580, 510, 0), (2630, 560, 330), "concrete")
ch.prop("Burner", (2396, 426, 0), (2484, 514, 110), "metal", shape="/Game/Custom/Models/lsw_burner/")   # tools/blender/burner.py, 1:1
ch.lamp((2400, 300, 310), kelvin=2200, intensity=6.0, radius=700)
ch.person("LeoDeck", (2330, 440), yaw=10)
ch.person("MrsTan", (2510, 560), yaw=-120, body="quinn", pose="hold")   # in DeckCam's view: her lines find her by name
ch.person("Neighbour2", (2540, 680), yaw=-135)   # off the void deck walker's loop (it passed 28 cm from 2590, 660)
ch.thing("Bench", (2250, 330, 23), "Sit with Leo", size=(120, 40, 46), mat="wood")
ch.point("Deck", (2050, 330), yaw=0)
ch.camera("DeckCam", (2150, 150, 165), look_at=(2380, 440, 140))

# The estate path, at night.
ch.ground("Path", 2800, 200, 7000, 1250, mat="asphalt", place="leo_path")    # footpath along the estate road (road edge north)
for x in (3800, 5200, 6900):
    ch.lamp((x, 430, 400), kelvin=2000, intensity=5.0, radius=700)
ch.thing("Lamp1", (3800, 410, 90), "Run", size=(15, 15, 180), mat="metal")
ch.thing("Lamp2", (5200, 410, 90), "Keep going", size=(15, 15, 180), mat="metal")
ch.thing("Rail", (6500, 405, 95), "Hold on", size=(120, 8, 10), mat="metal", hold=2.0)
ch.thing("Lamp3", (6900, 410, 90), "Keep going", size=(15, 15, 180), mat="metal")

ch.player((560, 120), yaw=105)

# Things of theirs to look at, the burner alight, then the real places around them.
ch.examine("ReturnPoster", (1000, 3, 90), "A Return Night poster. Lanterns, and a family on a sofa, all smiling at one man.",
           verb="Look at the poster", size=(60, 2, 80))
ch.examine("FormUnderBowl", (285, 1080, 75), "The form's still under the fruit bowl. Nobody's ticked it.",
           verb="Look at the form", size=(21, 30, 1))
ch.examine("JossPaper", (2520, 460, 0), "Gold paper folded into ingots, a whole evening's folding, waiting its turn.",
           size=(35, 25, 20), mat="gold")
ch.lamp((2440, 470, 90), kelvin=1900, intensity=2.0, radius=300, name="BurnerGlow")   # in the gap under the hood
ch.motion("BurnerFlicker", "flicker", (2440, 470, 90), light="BurnerGlow", rate=12, sound="amb_fire")
dress(ch, "Front", "front_counter")
dress(ch, "Kitchen", "hdb_kitchen", entry="W")
dress(ch, "VoidDeck", "void_deck")
dress(ch, "Path", "street")
ch.prop("Block", (1800, 0, 330), (2800, 1000, 360), "concrete")  # after the dressing: its footprint would refuse all of it

# The booking. The receptionist is kind.
ch.card("Day 2 · The Front")
ch.use("Screen")
ch.lines([line("RECEPTIONIST", "Return Night's our most requested date. It's our maintenance window, so families find it fitting."),
          line("LEO", "The twenty-ninth, then."),
          line("RECEPTIONIST", "Any special requests?"),
          line("LEO", "Piano.", pause=1.2)], camera="DeskCam")

# The card goes on the fridge.
ch.teleport("Home")
ch.use("FarewellCard")
ch.lines([line("FAREWELL SESSION", "Day 29 · 22:30 · Special requests: piano"),
          line("FAREWELL SESSION", "Your loved one will be taken through to Returns to be prepared and, where conditions allow, "
                                   "seated in the cradle. Please remain seated."),
          line("FAREWELL SESSION", "[Photo: the cradle, cabled into the floor.]", pause=1.5)])
ch.lines([line("JULIAN", "They give you a room. I'm what sits in the cradle.", pause=1.0)], camera="KitchenCam")

# J2: lines only. Whatever Julian says, Leo keeps the booking, and the card stays on the fridge.
ch.choice("", [opt("Accept it", effects=[fact("scene.Ch02.FarewellCard", "Accepted")], reply="All right."),
               opt("Refuse it", effects=[fact("scene.Ch02.FarewellCard", "Refused")], reply="I'm not sitting in it."),
               opt("Say nothing", effects=[fact("scene.Ch02.FarewellCard", "Silent")])], camera="KitchenCam")
ch.lines([line("LEO", "It's booked.", pause=1.5)], camera="KitchenCam")

# The burner. Mrs Tan, on speaker.
ch.card("Day 2 · The void deck")
ch.teleport("Deck")
ch.use("Bench")
ch.lines([line("MRS TAN", "You'll come and burn something for him this year?"),
          line("LEO", "Ma, he's here."),
          line("MRS TAN", "Not him.", pause=2.5)], camera="DeckCam")

# The pull. Nothing hurts yet: the grown tissue wants to go on. He runs until his legs shake and still wants more.
ch.card("Day 2 · Night")
ch.use("Lamp1")
ch.use("Lamp2")
ch.use("Rail")
ch.phone("Leo", [line("Leo", "Where are you?"), line("me", "Running.")], typed=True)
ch.use("Lamp3")
ch.end(next="Ch03")
ch.build()
