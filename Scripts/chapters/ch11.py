# Chapter 11 · Nothing Would Have Changed the Outcome, after the 07:40 kitchen (Kitchen0740). Rhea, Days 11-14.
# Vault: narrative/Act II - The Intersection.md (Chapter 11, R6, R7b, R7, fixed moves, closing state);
# Canon.md (the drafts; Mum · 21:52); characters/Rhea.md (Frayed: signed off sick after the warning).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch11", "Chapter 11 · Nothing Would Have Changed the Outcome", pov="Rhea", ambience="kitchen")

# The manager's office at the ambulance station.
ch.room("Office", 0, 0, 600, 450, floor="carpet", walls="paint", light="cold", place="jcd_office")
ch.window("Office", "E", 120, 330, time="day")
ch.prop("ManagerDesk", (200, 250, 0), (450, 330, 75), "wood")
ch.prop("Folder", (240, 270, 75), (300, 310, 78), "paper")
ch.person("Manager", (325, 385), yaw=270)
ch.thing("Reply", (325, 262, 78), "Read the reply", size=(21, 28, 1), mat="paper")
ch.camera("OfficeCam", (90, 70, 165), look_at=(325, 360, 140))

# Rhea's kitchen: the table, the sink under the black window.
ch.room("Kitchen", 0, 800, 500, 1200, floor="tile", walls="paint", light="dim", place="rhea_kitchen")  # HDB kitchen-dining, 5 x 4 m
ch.window("Kitchen", "N", 100, 400, time="night")
ch.prop("Table", (150, 920, 0), (350, 1050, 74), "wood")
ch.prop("Sink", (60, 1120, 0), (460, 1200, 90), "white")
ch.person("Maya", (260, 1090), yaw=90, body="quinn")
ch.thing("Phone", (250, 928, 75), "Hold backspace", size=(8, 15, 1), mat="screen", hold=2.5)
ch.thing("Mug", (320, 928, 80), "Take your mug", size=(9, 9, 10), mat="white", shape="cylinder")
ch.prop("SecondMug", (175, 970, 74), (184, 979, 84), "white", shape="cylinder")
ch.point("KitchenTable", (250, 860), yaw=90)
ch.point("KitchenDoor", (90, 870), yaw=15)
ch.camera("WindowCam", (250, 825, 175), look_at=(250, 1195, 150))

# Maya's old A&E: a corridor (2.4 m bed corridor with 3 m trolley bays on the south side, 12 m long).
ch.room("Corridor", 1000, 0, 2200, 540, floor="tile", walls="white", light="cold", place="hospital_corridor")
ch.prop("Bench", (1300, 470, 0), (1500, 530, 45), "wood")
ch.person("MayaAE", (1430, 380), yaw=0, body="quinn")
ch.person("Colleague", (1560, 380), yaw=180, body="quinn")
ch.thing("BenchSeat", (1350, 485, 46), "Sit down", size=(40, 30, 2), mat="wood")
ch.point("CorridorEnd", (1060, 350), yaw=0)   # off the wall: the dresser's seats go behind her
ch.camera("CorridorCam", (1495, 110, 165), look_at=(1495, 385, 140))   # side-on two-shot: down the corridor, Maya, the colleague and the passers-by stacked in one file

ch.player((325, 80), yaw=90)

# Things to look at: her PRF in the manager's folder, Mum's apron, the old staff photo.
ch.examine("PRF", (270, 290, 79), "The PRF from the Doyle call, in the folder. One box circled in red.", size=(21, 28, 1))
ch.examine("Apron", (497, 1000, 95), "Mum's apron on its hook. Washed since, still folded her way.", size=(2, 30, 40),
           mat="fabric")
# the staff photo at the far end: the rail and wheelchair stand under its old spot
ch.examine("StaffPhoto", (2120, 537, 95), "Staff photo, years old. Mum in the second row, laughing at something.",
           size=(60, 2, 40))
dress(ch, "Office", "bare")
dress(ch, "Kitchen", "hdb_kitchen")
dress(ch, "Corridor", "ae_corridor")

# Day 11: the service's reply to Claire. The written warning (fixed FMS -5); Maya barred. Choice R6.
ch.card("Day 11 · 10:15")
ch.use("Reply")
ch.lines([line("THE REPLY", "Our review found that nothing would have changed the outcome.", pause=1.5),
          line("MANAGER", "It's a written warning, Rhea."),
          line("MANAGER", "And the unit doesn't ride along. Not from today.")], camera="OfficeCam")
ch.choice("", [opt("Sign it", effects=[fact("state.Warning", "Signed")]),
               opt("Sign it and attach a statement", effects=[fact("state.Warning", "Statement")]),
               opt("Refuse to sign", effects=[fact("state.Warning", "Refused")], goto="refused")], camera="OfficeCam")
ch.goto("warned")
ch.label("refused")
ch.lines([line("MANAGER", "It goes on file anyway.")], camera="OfficeCam")
ch.label("warned")
ch.effect([metric("FMS", -5)])
# A Rhea who is Frayed when the warning lands is signed off sick from the next morning.
ch.effect([fact("state.SignedOffSick")], requires=[band("FMS", "Frayed")])
ch.phone("Rota", [line("Rota", "Day 12 · signed off sick"), line("Rota", "Day 13 · —"), line("Rota", "Day 14 · —")],
         requires=[band("FMS", "Frayed")])

# Day 12, 22:00: the draft moves home. Maya at the sink in the black window, her eyes on the screen.
ch.card("Day 12 · 22:00")
ch.teleport("KitchenTable")
ch.phone("Mum · 21:52", [line("Mum", "face feels funny… don't fuss… finish your shift, love, I'll"),
                         line("me", "on a job, ring you after x")])
ch.phone("Mum · 21:52", [line("me", "I didn't ring you after.")], typed=True, camera="WindowCam")
ch.use("Phone", effects=[fact("scene.Ch11.Deleted")])

# Day 13: Maya's old A&E. Choice R7b, then her trigger (no hazard marker), choice R7.
ch.card("Day 13 · Maya's old A&E")
ch.teleport("CorridorEnd")
ch.use("BenchSeat")
ch.lines([line("MAYA", "Was I on the night the roof leaked?"),
          line("COLLEAGUE", "We all thought, if only Rhea had been home.", pause=1.2)], camera="CorridorCam")
ch.choice("", [opt("\"I was on a call.\"", reply="I was on a call.", effects=[fact("scene.Ch11.SaidIt")]),
               opt("Say nothing")], timer=8, silence=1, camera="CorridorCam")
ch.choice("[family interview: Rhea] She'd have known exactly what was happening. She wouldn't have been frightened. "
          "She'd seen it a hundred times.",
          [opt("Keep", effects=[metric("RS_Maya", 10), fact("state.Fragment.MayaNotFrightened", "Kept")], goto="kept"),
           opt("Calibrate", effects=[metric("RS_Maya", -5), fact("state.Fragment.MayaNotFrightened", "Calibrated")],
               reply="Mum, come and sit down.")], aegis=True, camera="CorridorCam")
ch.goto("day14")
ch.label("kept")
ch.lines([line("MAYA", "She'd have known exactly what was happening. She wouldn't have been frightened."),
          line("MAYA", "I wasn't frightened. That part's true.", pause=1.5)], camera="CorridorCam")

# Day 14, 07:40: two mugs again (if purged, Maya has relearned the tea). Rhea doesn't ask.
ch.label("day14")
ch.card("Day 14 · 07:40")
ch.teleport("KitchenDoor")
ch.use("Mug", effects=[fact("scene.Ch11.TwoMugs")])
# Fixed move: staying off the news through Days 4-14 (no loud row over the lanyard, still Quiet).
ch.effect([metric("PTL", -5)], requires=[unless("state.Lanyard", "Loud"), band("PTL", "Quiet")])
ch.end(next="Ch12")
ch.build()
