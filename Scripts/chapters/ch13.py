# Chapter 13 · The Door (Rhea, Day 16, 07:40). Vault: design/Scene - Rhea Meets Vance.md, narrative/The Tipping Point.md.
# Keystone *The Door* sets flag.Trusted. Lean is a hidden scene counter kept as three facts
# (scene.Ch13.Lean1/2/3); at the end, a Trust-leaning Lean adds CD +3 per point (four gated effect beats).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

UNDER70 = [band("RS_Maya", "Flagged", negate=True), band("RS_Maya", "Broken", negate=True)]
OVER70 = [band("RS_Maya", "Nominal", negate=True), band("RS_Maya", "Anomalous", negate=True)]
SCANNED = unless("scene.Ch13.Scan", "Refused")


def lean(n, v):
    return when(f"scene.Ch13.Lean{n}", v)


ch = Chapter("Ch13", "Chapter 13 · The Door", pov="Rhea", ambience="kitchen")

ch.room("Kitchen", 0, 0, 500, 420, floor="tile", light="warm", place="rhea_kitchen")
ch.room("Hall", 500, 0, 950, 420, light="dim", place="rhea_living")             # the living room: an HDB front door opens straight into it
ch.room("Corridor", 950, -480, 1130, 920, floor="concrete", walls="white", light="cold", place="rhea_corridor")   # the common corridor
ch.opening("Kitchen", "E", 170, 270)
ch.opening("Hall", "W", 170, 270)
ch.opening("Hall", "E", 180, 260)                          # the front door
ch.opening("Corridor", "W", 180, 260)
ch.window("Kitchen", "S", 150, 330, time="day")            # 07:40: morning over the sink (the black window is the 22:00 drafts)
# the corridor's parapet side is open air between piers (it was a solid wall, lit white behind Vance); a pier stands right
# behind his head (DoorCam's line meets the parapet at y 190): open sky there shone through his hair and beard, white
for a, b in ((-440, -60), (0, 160), (220, 380), (440, 860)):
    ch.window("Corridor", "E", a, b, time="day", z0=100, z1=235, open=True)
ch.prop("Counter", (40, 10, 0), (400, 70, 92), "white")
ch.prop("MugOne", (180, 30, 92), (190, 40, 104), "white", shape="cylinder")
ch.prop("Table", (120, 250, 0), (280, 350, 74), "wood")
ch.person("Maya", (220, 110), yaw=90, body="quinn")
ch.person("VanceDoor", (1040, 220), yaw=180, hidden=True)
ch.person("Vance", (200, 385), yaw=-90, hidden=True)
ch.door("FrontDoor", (950, 180), width=80, yaw=90, verb="Answer the door")   # a real leaf: the knob hung in an empty doorway
ch.thing("Folder", (180, 290, 76), "Read the line he has underlined", size=(22, 30, 2), mat="paper", hidden=True)
ch.thing("Mug", (250, 320, 76), "Wash the mug he drank from", size=(9, 9, 11), mat="white", shape="cylinder", hidden=True)
ch.thing("AegisCard", (230, 335, 75), "Aegis card", size=(9, 5, 1), mat="white", hidden=True, enabled=False)
ch.point("KitchenSpot", (340, 200), yaw=160)
ch.camera("DoorCam", (830, 290, 168), look_at=(1040, 215, 158))   # over her shoulder, not through her head
ch.camera("KitchenCam", (440, 160, 170), look_at=(200, 330, 120))
ch.camera("MayaCam", (330, 300, 160), look_at=(220, 60, 140))
ch.player((330, 220), yaw=0)

# ---- things to look at; the flat dressed ----
ch.examine("Licence", (3, 330, 140), "Mum's Aegis licence on the wall. Unit 19. Licensed to this address.",
           size=(2, 21, 30))
ch.examine("Uniform", (880, 412, 110), "My uniform jacket on the hook. It still smells of the ambulance.",
           size=(40, 8, 70), mat="fabric")
dress(ch, "Kitchen", "hdb_kitchen")
dress(ch, "Hall", "hdb_living")
dress(ch, "Corridor", "hdb_corridor")

# ---- Beat 1: the door ----
ch.card("Day 16 · 07:40")
ch.use("FrontDoor", show=["VanceDoor"])
ch.lines([line("VANCE", "Someone signed something with my key at four this morning. I came here anyway.",
               requires=[when("state.Hold0402", "Held")]),
          line("VANCE", "Someone copied my key last night. I came here anyway.", requires=[unless("state.Hold0402", "Held")]),
          line("VANCE", "That should tell you how much this matters. You're Rhea. My name is Ethan Vance. I'd like to speak to your mother."),
          line("VANCE", "I deferred a purge on her last Wednesday. The rules say I see her within seven days.",
               requires=[when("state.Row19", "Deferred")]),
          line("VANCE", "Her purge didn't hold. She's making tea again, and there's a review open that has to close before Wednesday.",
               requires=[when("state.Row19", "Purged")])], camera="DoorCam")
ch.choice("", [opt("You've got two minutes.", effects=[fact("scene.Ch13.Lean1", "Even")]),
               opt("Are you here to take her?", effects=[fact("scene.Ch13.Lean1", "Up")]),
               opt("Wrong flat.", effects=[fact("scene.Ch13.Lean1", "Down")])], camera="DoorCam")
ch.lines([line("VANCE", "Then I'll be quick.", requires=[lean(1, "Even")]),
          line("VANCE", "No. I came alone. The visit's on the system. What I say in it isn't.", requires=[lean(1, "Up")]),
          line("MAYA", "Rhea? Is that the pharmacy?", requires=[lean(1, "Down")]),
          line("VANCE", "She's licensed to this address. I'd rather talk than file a report.", requires=[lean(1, "Down")])],
         camera="DoorCam")

# ---- Beat 2: the kitchen ----
ch.teleport("KitchenSpot", hide=["VanceDoor"], show=["Vance", "Mug"])
ch.lines([line("MAYA", "Morning. You look done in. Sit down."),
          line("MAYA", "You don't mind, love?", requires=[band("RS_Maya", "Nominal")]),
          line("MAYA", "Have hers. She won't drink it.", requires=[band("RS_Maya", "Nominal", negate=True)]),
          line("VANCE", "Thank you, Maya. May I scan her? Ten seconds. It doesn't hurt.")], camera="KitchenCam")
ch.choice("", [opt("Go on.", effects=[fact("scene.Ch13.Scan", "Yes"), fact("scene.Ch13.Lean2", "Up")]),
               opt("Ask her. She's not a piece of kit.", effects=[fact("scene.Ch13.Scan", "Asked"), fact("scene.Ch13.Lean2", "Up")]),
               opt("No scans. Talk, or leave.", effects=[fact("scene.Ch13.Scan", "Refused"), fact("scene.Ch13.Lean2", "Down")])],
          camera="KitchenCam")
ch.lines([line("VANCE", "You're right. Maya, may I?", requires=[when("scene.Ch13.Scan", "Asked")]),
          line("MAYA", "If it gets you out of my kitchen quicker, love.", requires=[when("scene.Ch13.Scan", "Asked")]),
          line("VANCE", "Then I'll listen instead.", requires=[when("scene.Ch13.Scan", "Refused")]),
          line("READER", "Fidelity · nominal", requires=[SCANNED, band("RS_Maya", "Nominal")]),
          line("VANCE", "She's fine.", requires=[SCANNED, band("RS_Maya", "Nominal")]),
          line("READER", "Fidelity · ANOMALOUS · schedule memory purge", pause=1.5, requires=[SCANNED, band("RS_Maya", "Anomalous")]),
          line("READER", "Fidelity · FLAGGED — pending review", pause=1.5, requires=[SCANNED, band("RS_Maya", "Flagged")]),
          line("READER", "Fidelity · FLAGGED — past breaking point", pause=1.5, requires=[SCANNED, band("RS_Maya", "Broken")])],
         camera="KitchenCam")

# ---- Beat 3: the question (Resonance Trigger; no hazard marker, no timer) ----
ch.lines([line("VANCE", "Sorry. Headache. Maya, when did you last feel unwell?"),
          line("MAYA", "I saw it in the mirror. I sat on the edge of the bath and I texted you. I told you to finish your shift because—", pause=2.5),
          line("READER", "[no source]", pause=1.5, requires=[SCANNED])], camera="MayaCam")
CALM = "Mum. Look at me. Count back from ten."
CALIBRATED = [fact("state.Fragment.NoSource", "Calibrated"), fact("scene.Ch13.Trigger", "Calibrated"),
              metric("RS_Maya", -5), metric("FMS", 2)]
ch.choice('[no source] "face feels funny… don\'t fuss… finish your shift, love, I\'ll"', [
    opt("Keep", reply="It's all right, Mum. Keep hold of it.",
        effects=[fact("state.Fragment.NoSource", "Kept"), fact("scene.Ch13.Trigger", "Kept"),
                 fact("scene.Ch13.Lean3", "Up"), metric("RS_Maya", 10)]),
    # ponytail: the Refusal threshold is RS 65; the kit's band edge is 70, so 65–69 calibrates normally.
    opt("Calibrate", reply=CALM, effects=CALIBRATED, requires=UNDER70),
    opt("Calibrate", reply=CALM, effects=CALIBRATED, requires=OVER70 + [when("flag.MayasRefusal")]),
    opt("Calibrate", reply=CALM, requires=OVER70 + [unless("flag.MayasRefusal")],
        effects=[fact("flag.MayasRefusal"), fact("state.MayasRefusalFragment", "NoSource"),
                 fact("state.Fragment.NoSource", "Kept"), fact("scene.Ch13.Trigger", "Refused"),
                 fact("scene.Ch13.Lean3", "Up"), metric("RS_Maya", 10)])], aegis=True, camera="KitchenCam")
CAL = [when("scene.Ch13.Trigger", "Calibrated")]
ch.lines([line("MAYA", "No, love. Not this one.", pause=1.5, requires=[when("scene.Ch13.Trigger", "Refused")]),
          line("MAYA", "Ten, nine, eight... I'm well, Doctor. Last calibration on the third. No complaints.", requires=CAL),
          line("VANCE", "That was the firmware answering. Not her.", requires=CAL),
          line("VANCE", "It doesn't hide a memory, you know. It deletes it.", requires=CAL)], camera="KitchenCam")
ch.choice("", [opt("Did she really think that?", effects=[fact("scene.Ch13.Stance", "Think")]),
               opt("You're guessing.", effects=[fact("scene.Ch13.Stance", "Guess")]),
               opt("Take her hand", effects=[fact("scene.Ch13.Stance", "Hand")])], camera="KitchenCam")
ch.lines([line("MAYA", "I think so, love. I can't find the rest.", requires=[when("scene.Ch13.Stance", "Think")] + UNDER70),
          line("MAYA", "I don't know what she thought. That was me.", requires=[when("scene.Ch13.Stance", "Think")] + OVER70),
          line("MAYA", "I expect I am, love.", requires=[when("scene.Ch13.Stance", "Guess")] + UNDER70),
          line("MAYA", "So are you.", requires=[when("scene.Ch13.Stance", "Guess")] + OVER70),
          line("MAYA", "Your hands are freezing. You haven't slept.", pause=1.5,
               requires=[when("scene.Ch13.Stance", "Hand"), band("FMS", "Frayed")]),
          line("MAYA", "Your hands are freezing. You've been out all night.", pause=1.5,
               requires=[when("scene.Ch13.Stance", "Hand"), band("FMS", "Frayed", negate=True)])], camera="KitchenCam")

# ---- Beat 4: the offer ----
ch.lines([line("VANCE", "\"Lab three sealed. All research staff report.\"", requires=[when("flag.Lockdown")]),
          line("VANCE", "They'll want to know where I am.", requires=[when("flag.Lockdown")]),
          line("VANCE", "Claire Doyle. Her mother was your patient on the second. She's complained to your service and to us.")],
         camera="KitchenCam", show=["Folder"])
ch.use("Folder")
ch.lines([line("DOYLE", "\"After Mum died, it asked me for her phone. It said they could have her home in six months. "
                        "I don't want her home. I want her to be allowed to be dead.\"", pause=2.0),
          line("VANCE", "She isn't wrong. That's the trouble."),
          line("VANCE", "You wrote her name under Persons present. That's how I found her.",
               requires=[when("state.PRF.PersonsPresent", "Maya")]),
          line("VANCE", "You wrote equipment fault. Her row came up on the tenth anyway.",
               requires=[when("state.PRF.PersonsPresent", "EquipmentFault")]),
          line("VANCE", "You left Persons present empty. Her row came up on the tenth.",
               requires=[unless("state.PRF.PersonsPresent", "Maya"), unless("state.PRF.PersonsPresent", "EquipmentFault")])],
         camera="KitchenCam")
ch.lines([line("VANCE", "Aegis doesn't measure what she just did. It measures how closely she matches what you told us about your mother. We call it Fidelity."),
          line("VANCE", "Under fifty, protocol says I purge her back to her onboarding backup. Eighteen months, gone. Or I cut out whatever's drifted, which comes to the same thing."),
          line("VANCE", "Under thirty, she's flagged. Her stabiliser stops, and her last dose is the clock."),
          line("RHEA", "And you're the man who runs the purges."),
          line("VANCE", "For eight years. Forty a week: a relationship, a town, a number, and one button."),
          line("VANCE", "Lately I've been opening the rows. I think some of them were people."),
          line("VANCE", "She was in my batch on the tenth. I held the button.", requires=[when("state.Row19", "Purged")]),
          line("VANCE", "I've started a patch. I call it Keel. It's meant to steady the sync without flattening her, the way a keel steadies a boat without stopping it. So far it's a file name."),
          line("VANCE", "What I can do now is a calibration. A damper. It steadies the bleeds for about ten days. It takes nothing out of her and it goes nowhere else."),
          line("VANCE", "I'd book it under my own name, at the clinic's side door, and it wouldn't show on her review. If anyone reads my bookings, I'm out of a job."),
          line("VANCE", "I'd rather you trusted me than needed me.", requires=[lean(1, "Up"), lean(2, "Up")]),
          line("VANCE", "I'd rather you trusted me than needed me.", requires=[lean(1, "Even"), lean(2, "Up"), lean(3, "Up")]),
          line("VANCE", "You don't have to like me. You have to decide.",
               requires=[lean(1, "Down"), lean(2, "Down"), unless("scene.Ch13.Lean3", "Up")])], camera="KitchenCam")

# Keystone: The Door
TRUST = [fact("flag.Trusted"), fact("state.Door", "Trust"), metric("CD", 10)]
ch.choice("", [
    opt("Do it.", hold=True, effects=TRUST + [fact("scene.Ch13.Door", "Do")]),
    opt("If you hurt her, I'll know where you live.", hold=True, effects=TRUST + [fact("scene.Ch13.Door", "Teeth")]),
    opt("Get out of my flat.", hold=True,
        effects=[fact("state.Door", "Hide"), fact("scene.Ch13.Door", "Out"), metric("FMS", -5), metric("CD", -5)]),
    opt("We'll manage on our own.", hold=True,
        effects=[fact("state.Door", "Hide"), fact("scene.Ch13.Door", "Manage"), metric("FMS", -5)])], camera="KitchenCam")

# Lean: CD +3 per point if it leans Trust (Lean1 ∈ Up/Even/Down, Lean2 ∈ Up/Down, Lean3 Up or unset)
ch.effect([metric("CD", 6)], requires=[lean(1, "Up"), lean(2, "Up")])
ch.effect([metric("CD", 3)], requires=[lean(1, "Even"), lean(2, "Up")])
ch.effect([metric("CD", 3)], requires=[lean(3, "Up"), lean(2, "Up")])
ch.effect([metric("CD", 3)], requires=[lean(3, "Up"), lean(2, "Down"), lean(1, "Up")])

ch.lines([line("VANCE", "Fair.", requires=[when("scene.Ch13.Door", "Teeth")]),
          line("VANCE", "Tonight, 22:00. The clinic's side door. I'll book her in as a calibration under my own code.",
               requires=[when("state.Door", "Trust")]),
          line("VANCE", "If you change your mind, it may be too late. Keep it anyway.", show=["AegisCard"],
               requires=[when("scene.Ch13.Door", "Manage")])], camera="KitchenCam")
ch.use("Mug", hide=["Vance"])
ch.phone("Unknown number", [line("Unknown number", "22:00. Side door. E.")], requires=[when("flag.Trusted")])
ch.end(next="Ch14")
ch.build()
