# Chapter 9 · The Night Desk, after the booth and the 02:40 pantry (NightDesk). Julian, Days 11-13.
# Vault: design/Julian Hacking Puzzles.md (The pantry, 0412's denied swipes, Getting the job);
# narrative/Act II - The Intersection.md (Chapter 9 scenes 3-5, J7, the J4 gap line).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch09b", "Chapter 9 · The Night Desk", pov="Julian", ambience="office")

# The Floor (L2): booths along the north wall, the key-room door on the west wall, the pantry through the east wall.
# 9 x 10 m of the open-plan floor (it runs on south, past the booths and desks).
ch.room("Floor", 0, -400, 900, 600, h=300, floor="carpet", walls="white", light="cold", place="aegis_floor")
ch.opening("Floor", "E", 250, 350)
ch.prop("KeyRoomDoor", (0, 180, 0), (8, 300, 210), "metal")
ch.prop("BoothDesk", (100, 480, 0), (400, 560, 75), "metal")
ch.prop("BoothScreen", (200, 545, 75), (300, 552, 130), "screen")
ch.prop("BoothDivider", (400, 420, 0), (408, 600, 140), "fabric")
ch.prop("BoothDesk2", (500, 480, 0), (800, 560, 75), "metal")
ch.prop("BoothScreen2", (600, 545, 75), (700, 552, 130), "screen")
ch.thing("Reader", (4, 320, 110), "Try the badge", size=(4, 10, 14), mat="dark")
ch.prop("DoorFrame", (0, 174, 0), (4, 306, 216), "dark")   # the key-room door read as a slab on a bare wall: frame, sign, extinguisher
ch.prop("ExitSign", (2, 215, 226), (6, 265, 240), "green")
ch.prop("Extinguisher", (0, 350, 15), (26, 366, 75), "red", "/Game/Custom/Models/lsw_extinguisher/@180")   # tools/blender/extinguisher.py, on its bracket
ch.thing("Booth", (250, 492, 77), "Search row 27", size=(40, 20, 2), mat="screen")
ch.point("ReaderSpot", (60, 320), yaw=180)
ch.point("BoothAisle", (250, 380), yaw=90)
ch.point("PantryDoor", (850, 320), yaw=0)
ch.camera("ReaderCam", (220, 430, 180), look_at=(15, 300, 110))
ch.camera("BoothCam", (110, 300, 170), look_at=(250, 520, 110))

ch.room("Pantry", 900, 0, 1200, 400, h=300, floor="tile", walls="white", light="cold", place="aegis_pantry")
ch.opening("Pantry", "W", 250, 350)
ch.prop("Counter", (1110, 40, 0), (1190, 360, 90), "wood")
ch.thing("Kettle", (1118, 200, 98), "Make a coffee", size=(16, 16, 22), mat="metal", shape="cylinder")
ch.person("Vance", (1000, 330), yaw=295, hidden=True)
ch.camera("PantryCam", (950, 70, 170), look_at=(1040, 280, 150))

# Julian and Leo's flat: the table with the radio, the washing machine.
ch.room("Flat", 0, 1000, 500, 1400, floor="floor", walls="paint", light="warm", place="leo_kitchen")  # HDB kitchen-dining, 5 x 4 m
ch.window("Flat", "N", 200, 400, time="day")
ch.prop("Table", (100, 1230, 0), (260, 1360, 74), "wood")
ch.prop("Radio", (150, 1280, 74), (185, 1298, 92), "dark")
ch.prop("WashingMachine", (410, 1310, 0), (490, 1390, 85), "white")
ch.person("Leo", (370, 1250), yaw=200)
ch.thing("Lanyard", (450, 1350, 87), "Take the lanyard", size=(30, 6, 1), mat="blue")
ch.point("FlatDoor", (70, 1080), yaw=35)
ch.camera("FlatCam", (150, 1100, 165), look_at=(400, 1300, 140))
ch.camera("RadioCam", (300, 1180, 150), look_at=(167, 1290, 95))

ch.player((250, 400), yaw=180)

# Things to look at: the induction pack, Faizal's cups, the tear-off calendar; mynas outside the flat by day.
ch.examine("InductionPack", (150, 505, 76), "Induction pack, open at the last page: Conduct. Someone has dog-eared it.",
           size=(21, 30, 2))
ch.examine("TehTarik", (1150, 90, 91), "Two teh tarik cups by the sink, both drained.", size=(8, 8, 12), mat="white",
           shape="cylinder")
ch.examine("Calendar", (3, 1200, 95), "The tear-off calendar. The pages left are getting thin.", size=(2, 15, 20))
ch.motion("Mynas", "bird", (300, 1550, 300))
dress(ch, "Floor", "office_floor")
dress(ch, "Pantry", "pantry")
dress(ch, "Flat", "hdb_kitchen")

# The door (two nights, 03:00). Not a choice: how he learns it needs more than a temp's badge.
ch.card("Day 11 · 03:00")
ch.use("Reader")
ch.lines([line("READER", "0412 · denied", pause=1.2)], camera="ReaderCam")

# Day 12: Vance in the pantry. "I'm there Sundays."
ch.card("Day 12 · 02:50")
ch.teleport("PantryDoor")
ch.use("Kettle")
ch.lines([line("VANCE", "My mother's at St Anne's."),
          line("VANCE", "She likes a piano. Nobody there can play it."),
          line("VANCE", "I'm there Sundays.", pause=1.2)], camera="PantryCam", show=["Vance"])
ch.card("Day 12 · 03:00")
ch.teleport("ReaderSpot", hide=["Vance"])
ch.lines([line("READER", "0412 · denied", pause=1.2)], camera="ReaderCam")

# The same night: row 27, Leo's interview in Leo's voice.
ch.teleport("BoothAisle")
ch.use("Booth")
ch.lines([line("ROW 27", "[family interview: Leo]"),
          line("LEO", "Singing. Our song. The whole way home.", pause=2.0)], camera="BoothCam")

# Day 13: the lanyard in the wash. Choice J7: quietly (PTL 0) or a shouting match the neighbours hear (PTL +5).
ch.card("Day 13 · 11:20")
ch.teleport("FlatDoor")
ch.use("Lanyard")
ch.lines([line("LEO", "You're working for them?")], camera="FlatCam")
ch.choice("", [opt("Quietly: \"They pay by the row.\"", effects=[fact("state.Lanyard", "Quiet")], reply="They pay by the row."),
               opt("Shout it", effects=[metric("PTL", 5), fact("state.Lanyard", "Loud")], reply="They pay by the row!",
                   goto="loud")], camera="FlatCam")
ch.lines([line("LEO", "By the row.", pause=1.2)], camera="FlatCam")
ch.goto("after")
ch.label("loud")
ch.lines([line("LEO", "Them. After that letter?"),
          line("JULIAN", "What was I meant to do?"),
          line("NEIGHBOUR", "Keep it down in there!", pause=1.2)], camera="FlatCam")
ch.label("after")
ch.effect([fact("scene.Ch09b.LanyardFound")])
# Gap line if *Singing* (J4, Ch07) was calibrated: the wedding song on the radio, after the row.
ch.lines([line("LEO", "We sang this all the way home. You don't remember the—"),
          line("JULIAN", "No.", pause=1.5)], camera="RadioCam",
         requires=[when("state.Fragment.JulianSinging", "Calibrated")])
ch.end(next="Floor0814")
ch.build()
