import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Chapter 6, The Wake. Rhea, Days 4-8 (vault: narrative/Act II - The Intersection.md, Chapter 6; R4, R4b, R5).
# Reads Act I chapter state: state.Doyle.Airway (R1, "MayaFirst"), state.Fragment.MayaWorkNotes2038 (Kept).
ch = Chapter("Ch06", "Chapter 6 · The Wake", pov="Rhea", ambience="street")
ch.sky("night")

# Rhea's flat: the kitchen (HDB kitchen with a dining table, 5 x 3.8 m).
ch.room("Flat", 0, 0, 500, 380, floor="tile", light="warm", place="rhea_kitchen")
ch.window("Flat", "E", 90, 290, time="day", name="FlatDaylight")   # 07:40: morning through the frosted kitchen window (lamps alone read as evening)
ch.prop("NightBlind", (493, 95, 92), (495, 285, 206), "fab_slate", hidden=True)  # Day 5, 03:00: drawn all the way down (linen read as a whiteboard)
ch.prop("NightBlindRoll", (489, 92, 206), (496, 288, 215), "metal", hidden=True)  # the roller's cassette at the top
ch.prop("NightBlindRail", (492, 93, 89), (496, 287, 93), "metal", hidden=True)  # its weighted bottom bar
ch.prop("Counter", (20, 300, 0), (260, 370, 90), "wood")
ch.prop("Table", (260, 130, 0), (400, 210, 74), "wood")  # 140 x 80 for four: a 90 cm walkway to the counter
ch.prop("Chair", (290, 85, 0), (340, 130, 45), "wood")  # pushed in
ch.thing("Mug", (160, 310, 92), "Pour it away", size=(9, 9, 10), mat="white", shape="cylinder")
ch.thing("Phone", (270, 195, 76), "Read the email", size=(8, 15, 1), mat="screen")
ch.thing("Letters", (350, 190, 76), "Open the letters", size=(22, 28, 2), mat="paper")
ch.person("Maya", (80, 240), yaw=0, body="quinn")
ch.person("MayaTable", (440, 180), yaw=180, hidden=True, body="quinn")
ch.camera("Kitchen", (110, 285, 168), look_at=(410, 185, 125))   # Maya across the table faces it; Rhea in the foreground

# The ambulance station crew room.
ch.room("Station", 800, 0, 1400, 450, floor="concrete", light="cold", place="jcd_crew")
ch.prop("Bench", (1200, 150, 0), (1320, 260, 80), "metal")
ch.prop("StockCupboard", (1330, 20, 0), (1395, 200, 200), "metal")
ch.thing("DrugBag", (1225, 205, 92), "Count the stock", size=(40, 30, 25), mat="red")
ch.person("Priya", (1050, 330), yaw=270, body="quinn")
ch.person("Porter", (1300, 390), yaw=200)
ch.point("StationIn", (900, 205), yaw=0)
ch.camera("Crew", (880, 420, 170), look_at=(1150, 260, 120))

# The void deck under Irene's block: the wake tent.
ch.ground("VoidDeck", 0, 700, 1200, 1300, mat="concrete", place="doyle_wake")
ch.prop("DeckSlab", (0, 700, 300), (1200, 1300, 320), "concrete")
ch.prop("PillarA", (60, 720, 0), (110, 770, 300), "concrete")
ch.prop("PillarB", (1100, 720, 0), (1150, 770, 300), "concrete")
ch.prop("PillarC", (60, 1180, 0), (110, 1230, 300), "concrete")
ch.prop("TentCanopy", (420, 820, 240), (1000, 1180, 250), "white")
ch.prop("Chairs", (480, 1060, 0), (800, 1110, 45), "metal")
ch.prop("Coffin", (930, 980, 0), (990, 1160, 90), "wood")
ch.prop("PeanutTable", (560, 1185, 0), (660, 1240, 75), "white")
ch.prop("UrnTable", (830, 860, 0), (900, 930, 80), "metal")
ch.prop("Letterboxes", (130, 1245, 0), (330, 1295, 180), "metal")
ch.thing("TentPole", (420, 990, 100), "Go in", size=(8, 8, 200), mat="metal", shape="cylinder")
ch.thing("TeaUrn", (865, 895, 100), "Pour a tea", size=(25, 25, 40), mat="metal", shape="cylinder")
ch.person("MayaWake", (180, 1080), yaw=0, body="quinn")
ch.person("MayaLetterbox", (230, 1200), yaw=90, hidden=True, body="quinn")
ch.person("Claire", (440, 900), yaw=180, body="quinn", pose="hold")
ch.person("ClaireUrn", (930, 800), yaw=180, hidden=True, body="quinn")
ch.point("VDIn", (150, 1000), yaw=0)
ch.lamp((250, 1000, 280), kelvin=3200, intensity=6, radius=700)
ch.lamp((700, 1000, 235), kelvin=3000, intensity=8, radius=800)
ch.camera("Tent", (300, 850, 170), look_at=(440, 910, 150))
ch.camera("Urn", (760, 760, 170), look_at=(930, 810, 150))

# A hawker centre at 3 a.m.
ch.ground("Hawker", 1300, 700, 2700, 1700, mat="concrete", place="hawker")  # a hawker centre hall, 14 x 10 m
ch.prop("HawkerTable", (1550, 900, 0), (1650, 1000, 75), "white", shape="cylinder")   # on its pedestal, stools round it
ch.prop("FoodStall", (1700, 720, 0), (1890, 820, 220), "metal")
ch.thing("Tray", (1565, 950, 78), "Sit down", size=(35, 25, 4), mat="red")
ch.person("MayaHawker", (1600, 1060), yaw=270, body="quinn")
ch.point("HawkerIn", (1380, 950), yaw=0)
ch.lamp((1600, 950, 300), kelvin=4500, intensity=8, radius=700)
ch.camera("HawkerCam", (1450, 1120, 160), look_at=(1600, 1000, 110))

ch.player((420, 290), yaw=180)

# Things to look at, and life: the light over the table, a relative keeping vigil, mynas roosting at dusk.
ch.lamp((330, 175, 200), kelvin=2900, intensity=3, radius=300, name="TableLamp")
ch.switch("KitchenSwitch", (3, 60, 95), ["TableLamp"])
ch.examine("Pencil", (300, 150, 76), "Mum's pencil, sharpened with a knife. She never trusted a sharpener.",
           size=(1, 16, 1), mat="yellow")
ch.examine("Rosary", (520, 1085, 46), "A rosary on a folding chair. Nobody has claimed it.", size=(6, 12, 1), mat="dark")
ch.examine("PeanutCups", (610, 1212, 76), "Peanuts in paper cups. Every wake has the same peanuts.",
           size=(30, 20, 6), mat="paper")
ch.walker("Mourner", [(1060, 830), (1060, 1150)], body="manny", speed=105, pause=8)
ch.motion("Mynas", "bird", (600, 650, 280))
dress(ch, "Flat", "hdb_kitchen")
dress(ch, "Station", "crew_room")
dress(ch, "VoidDeck", "wake", entry="W")
dress(ch, "Hawker", "hawker")

# Day 4: the 07:40 mugs (a Frayed Rhea leaves hers full on the counter), then the complaint.
ch.card("Day 4 · 07:40")
ch.use("Mug", requires=[band("FMS", "Frayed", negate=True)])
ch.use("Phone")
ch.lines([line("AMBULANCE SERVICE", "A complaint has been received about the attendance at 23:30 on Day 2. The complainant writes:"),
          line("CLAIRE DOYLE", "After Mum died, it asked me for her phone. It said they could have her home in six months. I don't want her home. I want her to be allowed to be dead."),
          line("CLAIRE DOYLE", "There was a third person in the ambulance."),
          line("CLAIRE DOYLE", "They left her airway for forty seconds to see to it.", requires=[when("state.Doyle.Airway", "MayaFirst")]),
          line("CLAIRE DOYLE", "It held my hand and called me Rhea.", requires=[when("state.Fragment.MayaWorkNotes2038", "Kept")])])

# Day 5, 03:00: the letters, and Maya's trigger over them (R4, no hazard marker, no timer).
ch.card("Day 5 · 03:00")
ch.use("Letters", hide=["Maya", "FlatDaylight"], show=["MayaTable", "NightBlind", "NightBlindRail", "NightBlindRoll"])
ch.lines([line("LETTER", "Arrears: licence. Arrears: loan, onboarding fee."),
          line("LETTER", "Mobile line (Mum): $12.90/month."),
          line("LETTER", "Niche lease (Mum): auto-renewed."),
          line("MAYA", "You've read that letter four times. Is it the licence?"),
          line("RHEA", "It's fine. Go back to standby."),
          line("MAYA", "You're doing the thing with your jaw. You did that when you were six and had the fever—")],
         camera="Kitchen")
ch.choice("[family interview: Rhea]  \"She did a double shift the night I had a fever. Came home at six with her badge "
          "still on and sat on the floor by my bed till I woke up. She never said she was tired.\"",
          [opt("Keep", effects=[metric("RS_Maya", 5), fact("state.Fragment.R4", "Kept")],
               reply="Stay with it. Tell me what you remember."),
           opt("Calibrate", effects=[metric("RS_Maya", -5), fact("state.Fragment.R4", "Calibrated")],
               reply="Mum. Look at me. Count the cupboard doors.")],
          aegis=True, camera="Kitchen")
ch.lines([line("MAYA", "Six doors.", requires=[when("state.Fragment.R4", "Calibrated")]),
          line("MAYA", "Your account is two months in arrears. Options: an extra shift, a loan, or the stock in the bag.",
               requires=[when("state.Fragment.R4", "Calibrated")]),
          line("MAYA", "I sat on the floor. My back was killing me.", requires=[when("state.Fragment.R4", "Kept")]),
          line("MAYA", "Don't take anything from that ambulance, love. I didn't do double shifts so you could lose your badge.",
               requires=[when("state.Fragment.R4", "Kept")]),
          line("RHEA", "Then help me find another way.", requires=[when("state.Fragment.R4", "Kept")])],
         camera="Kitchen")

# Day 5, on shift: gallows humour with Priya (light on purpose).
ch.card("Day 5 · 23:40 · Station")
ch.teleport("StationIn")
ch.lines([line("PRIYA", "Fish-hook. Through the thumb. He wants to keep the hook."),
          line("RHEA", "Did he catch anything?"),
          line("PRIYA", "Us.")], camera="Crew")

# Day 6: the wake on the void deck (R4b).
ch.card("Day 6 · 19:30 · The wake")
ch.teleport("VDIn")
ch.use("TentPole")
ch.lines([line("CLAIRE", "Not in here.")], camera="Tent")
ch.choice("", [opt("Apologise", reply="I'm sorry.", effects=[fact("scene.Ch06.Tent", "Apologised")]),
               opt("\"She's with me.\"", reply="She's with me.", effects=[fact("scene.Ch06.Tent", "WithMe")]),
               opt("Say nothing", effects=[fact("scene.Ch06.Tent", "Silent")])],
          timer=8, silence=2, camera="Tent")
ch.use("TeaUrn", hide=["MayaWake", "Claire"], show=["MayaLetterbox", "ClaireUrn"])
ch.lines([line("CLAIRE", "I thought it was the pan lid.")], camera="Urn")

# Day 8: the drug bag (R5). Selling sets Theft; otherwise the missed licence payment lands.
ch.card("Day 8 · 19:00 · Shift change")
ch.teleport("StationIn")
ch.lines([line("PORTER", "There's a phone-repair stall in the electronics mall. They buy."),
          line("PRIYA", "You've stopped eating on shift.")], camera="Crew")
ch.use("DrugBag")
ch.choice("", [opt("Sell the stock at the stall", effects=[fact("flag.Theft"), fact("state.DrugBag", "Sold")]),
               opt("Take an extra paid shift", effects=[metric("FMS", 5), metric("FMS", -10), fact("state.DrugBag", "ExtraShift")]),
               opt("Let Priya write \"breakage\"", effects=[metric("FMS", 5), metric("FMS", -10), fact("state.DrugBag", "Breakage")])],
          camera="Crew")
ch.phone("Aegis Licensing", [line("Aegis Licensing", "Payment received. Your licence is current.", requires=[when("flag.Theft")]),
                             line("Aegis Licensing", "Your licence payment is overdue.", requires=[unless("flag.Theft")])])

# 03:00, a hawker centre: mee siam.
ch.card("03:00 · Hawker centre")
ch.teleport("HawkerIn")
ch.use("Tray")
ch.lines([line("MAYA", "Mee siam, please."),
          line("RHEA", "You never ate spicy."),
          line("MAYA", "Didn't I?"),
          line("MAYA", "What did we eat, the night you qualified?")], camera="HawkerCam")
ch.end(next="Ch07")
ch.build()
