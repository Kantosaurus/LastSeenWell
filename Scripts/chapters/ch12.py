# Chapter 12 · The Fifteenth Night (Vance, then Julian; Days 15–16). Vault: narrative/The Tipping Point.md,
# design/Julian Hacking Puzzles.md ("The heist", "Clean Hands", "The key server and Wren's rig", "04:02").
# Julian is the player; Vance's keystone *The Badge* is a watched scene in the pantry with a held choice.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch12", "Chapter 12 · The Fifteenth Night", pov="Julian", ambience="office")

# ---- the Floor (booth, pantry counter, stairwell door) and the key room ----
ch.room("Floor", 0, 0, 1200, 600, floor="carpet", light="dim", place="aegis_floor")
ch.room("KeyRoom", 1200, 100, 1700, 500, floor="concrete", walls="white", light="cold", place="aegis_keyroom")
ch.opening("Floor", "E", 300, 420)
ch.opening("KeyRoom", "W", 300, 420)
ch.opening("Floor", "S", 980, 1100)                       # the stairwell
ch.window("Floor", "N", 680, 1160, time="night", z0=100, z1=260)   # the city at 23:30 behind Vance
ch.prop("BoothDesk", (60, 240, 0), (150, 360, 74), "wood")
ch.prop("BoothScreen", (70, 270, 74), (80, 330, 112), "screen")
ch.prop("Counter", (480, 500, 0), (640, 590, 92), "white")
ch.prop("Rack", (1610, 280, 0), (1680, 440, 200), "dark")
ch.person("Vance", (700, 470), yaw=180)
ch.person("Faizal", (1040, 100), yaw=90, hidden=True)
ch.thing("Rig", (120, 300, 80), "Take out Wren's rig", size=(30, 20, 14), mat="fabric")
ch.thing("Badge", (560, 520, 93), "Take Vance's badge", size=(6, 9, 1), mat="blue")
ch.thing("Reader", (1190, 450, 120), "Swipe Vance's badge", size=(4, 8, 12), mat="screen", hidden=True)
ch.thing("KeyDoor", (1198, 437, 105), "Force the door", size=(3, 10, 16), mat="metal", hold=1.0, hidden=True)   # the lock plate on the wall by the doorway (at 1190, 360 a handle hung in the empty doorway)
ch.thing("KeyServer", (1590, 360, 100), "Plug the rig into the maintenance port", size=(10, 30, 10), mat="metal")
ch.point("Booth", (230, 300), yaw=180)
ch.point("KeyRoomIn", (1300, 360), yaw=0)
ch.camera("PantryCam", (420, 300, 170), look_at=(620, 500, 130))
ch.camera("FaizalCam", (850, 320, 170), look_at=(1040, 100, 130))
ch.camera("ServerCam", (1330, 200, 170), look_at=(1620, 360, 120))
# "dim" left both faces black against the window: the one bank of lights left on over the pantry, and the corridor's
ch.lamp((640, 390, 250), kelvin=4300, intensity=2.5, radius=320, name="LateBank")
ch.lamp((990, 170, 240), kelvin=4000, intensity=2.0, radius=260, name="CorridorSpill")

# ---- Leo's kitchen, 04:02 (an HDB kitchen, 3.4 x 4 m) ----
ch.room("Kitchen", 0, 1200, 340, 1600, floor="tile", light="dim", place="leo_kitchen")
ch.window("Kitchen", "N", 110, 310, time="night")              # the block opposite, a few windows still lit
ch.opening("Kitchen", "E", 1480, 1570)
ch.room("KitchenHall", 340, 1400, 640, 1640, light="dim", place="leo_living")   # the dark hall Leo comes from: the doorway opened onto the street
ch.opening("KitchenHall", "W", 1480, 1570)
ch.prop("Table", (120, 1340, 0), (260, 1440, 74), "wood")
ch.prop("Fridge", (20, 1500, 0), (90, 1590, 180), "white")
# the tear-off calendar: it does not move
ch.examine("Calendar", (336, 1400, 140), "The tear-off calendar. Today's page is still on.", size=(8, 40, 32))   # on the wall: at y 1530 it hung in the doorway, and before that in the window
ch.person("Leo", (300, 1530), yaw=200, hidden=True)               # in the doorway, in the jumper he sleeps in
ch.thing("Laptop", (190, 1390, 76), "Open the shipment request", size=(34, 24, 2), mat="screen")
ch.point("KitchenSpot", (190, 1260), yaw=90)
ch.camera("KitchenCam", (60, 1240, 165), look_at=(240, 1480, 130))

ch.player((430, 400), yaw=40)

# ---- things to look at, and life ----
ch.examine("FarewellCard", (92, 1545, 125), "The Farewell card. Day 29, 22:30. Special requests: piano.", size=(1, 15, 22))
ch.examine("VanceMug", (615, 560, 92), "Vance's mug, upside down on the counter. Rinsed, like always.",
           size=(9, 9, 11), mat="white", shape="cylinder")
ch.door("StairDoor", (1100, 0), width=110, yaw=180, mat="metal")   # the stairwell fire door
ch.lamp((170, 1400, 245), kelvin=2700, intensity=3.0, radius=350, name="KitchenLight")
ch.switch("KitchenSwitch", (336, 1455, 130), ["KitchenLight"])
dress(ch, "Floor", "office_floor")
dress(ch, "KeyRoom", "key_room")
# the pantry corner's wall (bare grey over the counter while you take the badge): wall cabinets and the floor's noticeboard
ch.prop("PantryCabinets", (480, 565, 150), (640, 600, 220), "white", shape="/Game/Custom/Models/lsw_wall_unit2/@180!#Body=cabinet")
ch.prop("PantryBoard", (330, 597, 105), (450, 600, 185), "white", shape="/Game/Custom/Models/lsw_noticeboard/@180!")
dress(ch, "Kitchen", "hdb_kitchen")

# ---- Day 15, 23:30: The Badge (Vance's keystone, watched) ----
ch.card("Day 15 · 23:30")
ch.lines([line("VANCE", "Lock up for me?", pause=1.2)], camera="PantryCam")
ch.choice("Vance's badge, on the counter between them.", [
    opt("Leave it", hold=True, effects=[fact("flag.Badge"), fact("state.Heist.Route", "Badge"), metric("CD", 10)]),
    opt("Take it home", hold=True, effects=[fact("state.Heist.Route", "Forced")])], camera="PantryCam")
ch.lines([line("VANCE", "Forget I asked.", requires=[unless("flag.Badge")], hide=["Badge"]),
          line("VANCE", "Goodnight.", hide=["Vance"])], camera="PantryCam")

# ---- Day 16, 03:00: the heist ----
ch.card("Day 16 · 03:00")
ch.teleport("Booth")
ch.use("Rig", effects=[fact("scene.Ch12.Rig")])
ch.goto("forced", requires=[unless("flag.Badge")])

# the badge route: quiet
ch.use("Badge")
ch.lines([line("FAIZAL", "You're early, abang."), line("JULIAN", "Couldn't sleep.")], camera="FaizalCam", show=["Faizal"])
ch.use("Reader", show=["Reader"], effects=[fact("scene.Ch12.Swipe0302"), metric("PTL", -5)])
ch.goto("keyroom")

# the forced route: Lockdown, and Clean Hands
ch.label("forced")
ch.use("KeyDoor", show=["KeyDoor"], effects=[fact("flag.Lockdown"), metric("PTL", 15)])
ch.lines([line("RADIO", "All stations. Floor lockdown. Key room door."),
          line("FAIZAL", "Abang, please. I'll get charged.")], camera="FaizalCam", show=["Faizal"])
ch.choice("", [
    opt("Talk him down", reply="Sit down, Faizal. You never saw me.",
        effects=[fact("state.Heist.Faizal", "Talked"), metric("PTL", -5)], goto="keyroom"),
    opt("Lock him in the pantry", effects=[fact("state.Heist.Faizal", "Locked"), metric("PTL", -5)], goto="keyroom"),
    opt("Hold him down", goto="hold")], camera="FaizalCam")
ch.label("hold")
ch.lines([line("RADIO", "Faizal? Faizal, check in.", pause=1.5)], camera="FaizalCam")
ch.choice("", [
    opt("Let go", effects=[fact("state.Heist.Faizal", "Released"), metric("PTL", -5)]),
    opt("Keep holding", hold=True, effects=[fact("flag.Lethal"), fact("state.Heist.Faizal", "Lethal"), metric("PTL", 25)])],
    camera="FaizalCam")
ch.lines([line("RADIO", "Faizal?", pause=2.5)], camera="FaizalCam", requires=[when("flag.Lethal")])

# ---- the key room: the rig copies, the trigger, Wren's price ----
ch.label("keyroom")
ch.teleport("KeyRoomIn", hide=["Faizal"])
ch.use("KeyServer", effects=[fact("scene.Ch12.KeyCopied")])
ch.choice("[family interview: Leo] The wet bend. The radio. Both of you singing.", [
    opt("Keep", effects=[fact("state.Fragment.WetBend", "Kept"), metric("RS_Julian", 5), metric("PTL", 10)]),
    opt("Calibrate", effects=[fact("state.Fragment.WetBend", "Calibrated"), metric("RS_Julian", -5)])],
    timer=8, silence=1, aegis=True, camera="ServerCam")
ch.lines([line("JULIAN", "(sings the next line, out loud, over the fans)")], camera="ServerCam",
         requires=[when("state.Fragment.WetBend", "Kept")])
ch.lines([line("WREN", "Leave it an hour after you go, love. That's all.")], camera="ServerCam")
ch.choice("Relay · 60:00", [opt("Leave it", effects=[fact("flag.Relay")]), opt("Pull it")], camera="ServerCam")

# ---- 04:02, Leo's kitchen ----
ch.card("04:02 · Leo's kitchen")
ch.teleport("KitchenSpot")
ch.use("Laptop")
ch.choice("Shipment request · unit 27 · sign with the copied key", [
    opt("Sign", hold=True, effects=[fact("state.Hold0402", "Held")]),
    opt("Let go", effects=[fact("state.Hold0402", "LetGo")])])
ch.lines([line("SCREEN", "Signature: Aegis root · authorised", requires=[when("state.Hold0402", "Held")]),
          line("SCREEN", "stabiliser loaded: none", requires=[when("state.Hold0402", "Held")]),
          line("SCREEN", "remaining dose: 14 d", pause=1.5, requires=[when("state.Hold0402", "Held")]),
          line("LEO", "Did it work?", show=["Leo"]),
          line("JULIAN", "It says yes.", requires=[when("state.Hold0402", "Held")]),
          line("JULIAN", "I didn't try.", requires=[when("state.Hold0402", "LetGo")])], camera="KitchenCam")
ch.end(next="Ch13")
ch.build()
