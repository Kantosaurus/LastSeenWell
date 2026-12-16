# Chapter 1 · Introduction (Julian, Day 1). Vault: narrative/Act I - The Inciting Incident.md (Ch1 scenes 2-4),
# mechanics/Resonance Triggers.md (Example script: Julian, Day 1 = trigger J1, untimed, no hazard marker).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

ch = Chapter("Ch01", "Chapter 1 · Introduction", pov="Julian", ambience="room")

# Leo's three-room flat in Jacinto: living room (upright piano), hall (the mat), kitchen (table, fruit bowl, calendar).
ch.room("Living", 0, 0, 500, 450, light="warm", place="leo_living")
ch.room("Hall", 500, 0, 700, 450, light="dim", place="leo_hall")
ch.room("Kitchen", 0, 450, 500, 800, floor="tile", light="dim", place="leo_kitchen")
ch.window("Kitchen", "N", 150, 350, time="day")                # the block across, laundry on its poles
ch.opening("Living", "E", 180, 280); ch.opening("Hall", "W", 180, 280)
ch.opening("Living", "N", 140, 320); ch.opening("Kitchen", "S", 140, 320)
ch.window("Living", "S", 150, 350, time="day")

ch.prop("Piano", (10, 150, 0), (70, 300, 125), "dark")
ch.prop("FrontDoor", (690, 180, 0), (700, 270, 210), "dark")
ch.prop("Mat", (620, 190, 0), (680, 260, 1), "fabric")
ch.prop("NicheEnvelope", (640, 215, 1), (662, 230, 2), "paper")
ch.prop("Table", (150, 580, 0), (350, 700, 74), "wood")
ch.prop("FruitBowl", (280, 610, 74), (330, 660, 92), "white", shape="cylinder")

ch.person("LeoPiano", (60, 360), yaw=-60)
ch.person("LeoHall", (610, 225), yaw=0, hidden=True)          # in the hall, his back to the room
ch.person("LeoTurned", (610, 225), yaw=180, hidden=True)
ch.person("LeoKitchen", (300, 735), yaw=-90, hidden=True)

ch.thing("Keys", (80, 225, 72), "Play the twelve bars", size=(20, 140, 6), mat="white")
ch.thing("Letter", (220, 595, 76), "Read the letter", size=(21, 30, 2), mat="paper")
ch.thing("Form", (305, 635, 75), "Read the form", size=(21, 30, 1), mat="paper", hidden=True, enabled=False)
ch.thing("Calendar", (60, 452, 140), "Tear off today's page", size=(30, 2, 40), mat="paper")
ch.thing("Chair", (250, 550, 23), "Sit down", size=(44, 40, 46), mat="wood")

ch.point("Night", (250, 495), yaw=90)
ch.camera("HallBack", (300, 260, 165), look_at=(610, 225, 150))
ch.camera("LeoFace", (525, 245, 160), look_at=(610, 225, 160))
ch.camera("TableCam", (450, 500, 150), look_at=(280, 700, 110))
ch.player((130, 225), yaw=180)

# Things of theirs to look at, then the real flat around them (the Hall is the flat's own entrance: no kit fits it).
ch.examine("SheetMusic", (72, 225, 95), "Leo's pencilled twelve bars. No title at the top. There never was one.",
           verb="Look at the music", size=(2, 40, 28))
ch.examine("NicheNotice", (651, 222, 2), "The columbarium's envelope. Niche C-4-117: lease renewal due.",
           verb="Look at the envelope", size=(22, 15, 1))
dress(ch, "Living", "hdb_living")
dress(ch, "Kitchen", "hdb_kitchen", entry="W")
dress(ch, "Hall", "bare")

# 07:10, the twelve bars. The input stops on the first chord of bar twelve whatever the player presses.
ch.card("Day 1 · 07:10")
ch.use("Keys")
ch.lines([line("JULIAN", "Same place. Don't show me. I want to get there myself.", pause=13.5)])   # after the twelve bars (sfx_piano, 13 s)

# Two envelopes on the mat. Leo opens Aegis's first, in the hall, his back to the room.
ch.lines([line("LEO", "Give me a minute.", pause=1.0)], camera="HallBack", hide=["LeoPiano"], show=["LeoHall"])

# J1: Aegis self-maintenance prompt. No hazard marker, no timer. Keep RS +10 (core), Calibrate RS -5.
ch.choice("[voice memo, 2044] Leo, it's me. I'm outside the hall. I can hear you playing through the wall. "
          "Take as long as you want. I'll wait.",
          [opt("Keep", effects=[metric("RS_Julian", 10), fact("scene.Ch01.VoiceMemo", "Kept")],
               reply="Take as long as you want."),
           opt("Calibrate", effects=[metric("RS_Julian", -5), fact("scene.Ch01.VoiceMemo", "Calibrated")])],
          aegis=True, camera="HallBack")

# Leo turns round. Julian sees his face before Leo can compose it: relief, then shame.
ch.lines([line("LEO", "It's from Aegis.", pause=2.5)], camera="LeoFace", hide=["LeoHall"], show=["LeoTurned"])

# The letter. Leo puts the form on the table, unticked, the fruit bowl on top of it. Julian keeps the letter.
ch.use("Letter", hide=["LeoTurned"], show=["LeoKitchen"])
ch.lines([line("AEGIS BIOTECH", "Licensee notice. Unit status: flagged — pending review. Fidelity 28."),
          line("AEGIS BIOTECH", "Shipments suspended. Your unit's current dose will sustain normal function for approximately 30 days."),
          line("AEGIS BIOTECH", "[ ] Restore to onboarding backup and receive one month's licence free."),
          line("AEGIS BIOTECH", "Many families use this time for a second goodbye. See the enclosed leaflet: The Farewell Session."),
          line("AEGIS BIOTECH", "14.3 Aegis may restore all units to their onboarding configuration in the event of a network integrity incident."),
          line("AEGIS BIOTECH", "Anomaly Protocol v4 · E. Vance", pause=1.5)],
         show=["Form"], hide=["Letter"])

# Leo's mother rings about the offerings. He says he's busy.
ch.lines([line("LEO", "Ma."), line("LEO", "I'm busy, Ma. I'll ring you.", pause=1.2)])

# No timer appears. The tear-off calendar is the only countdown in the game.
ch.use("Calendar")

# Leo's plea. The kitchen, the overhead light off, the form under the fruit bowl between them.
ch.card("Day 1 · Night")
ch.teleport("Night")
ch.use("Chair")
ch.lines([line("LEO", "You were home four months after the funeral. I never had one day where he was gone.", pause=1.0),
          line("JULIAN", "Nobody gets a first one.", pause=1.0),
          line("LEO", "I did. You're it.", pause=2.5)], camera="TableCam")
ch.end(next="Ch02")
ch.build()
