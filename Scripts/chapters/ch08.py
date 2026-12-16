import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Chapter 8, Sunday. Vance, Days 4-9 (vault: Act II - The Intersection.md, Chapter 8). He has no input here; he reads.
# Reads Act I chapter state: state.PRF.PersonsPresent (Maya / EquipmentFault / Blank), state.Doyle.Airway (R1),
# state.Fragment.MayaWorkNotes2038 (R2), which set the DOYLE file's wording.
ch = Chapter("Ch08", "Chapter 8 · Sunday", pov="Vance", ambience="office")

# Vance's office.
ch.room("Office", 0, 0, 500, 400, floor="carpet", walls="white", light="cold", place="aegis_office")
ch.prop("Desk", (150, 300, 0), (350, 380, 74), "wood")
ch.thing("Terminal", (250, 305, 95), "Open the DOYLE file", size=(50, 4, 35), mat="screen")

# St Anne's: the lobby with the kiosk and the clerk, Agnes by the piano.
ch.room("StAnnes", 0, 800, 900, 1200, floor="floor", light="warm", place="st_annes")
ch.window("StAnnes", "N", 450, 750, time="day")
ch.prop("ClerkDesk", (250, 1080, 0), (370, 1140, 100), "wood")
ch.prop("Piano", (750, 1120, 0), (880, 1190, 110), "dark")
ch.thing("Kiosk", (120, 1080, 90), "Read the kiosk", size=(50, 30, 180), mat="screen")
ch.thing("Chair", (640, 1000, 23), "Sit with her", size=(45, 45, 45), mat="fabric")
ch.person("Clerk", (310, 1165), yaw=270)
ch.person("Agnes", (720, 1000), yaw=180, body="quinn", pose="hold")
ch.point("LobbyIn", (200, 850), yaw=90)
ch.camera("AgnesCam", (520, 900, 160), look_at=(720, 1000, 150))
ch.camera("Lobby", (380, 850, 170), look_at=(200, 1100, 140))

# The meeting room: four slides.
ch.room("Meeting", 1000, 0, 1800, 500, floor="carpet", walls="white", light="cold", place="aegis_meeting")
ch.prop("MeetingTable", (1350, 150, 0), (1650, 300, 74), "wood")
for k, (x, y0) in enumerate([(1403, 85), (1500, 85), (1597, 85), (1403, 310), (1597, 310)]):   # Kessler stands in the gap
    ch.prop(f"MeetChair{k}", (x - 23, y0, 0), (x + 23, y0 + 55, 84), "dark")
ch.prop("Screen", (1788, 150, 100), (1798, 350, 220), "screen")
ch.thing("Clicker", (1362, 225, 76), "Click past it", size=(6, 12, 3), mat="dark")
ch.person("Kessler", (1500, 340), yaw=270, body="quinn")
ch.point("MeetingIn", (1120, 225), yaw=0)   # room to stand back: the camera kept hitting the wall
ch.camera("Slides", (1330, 225, 160), look_at=(1795, 250, 160))
ch.camera("Table", (1710, 60, 165), look_at=(1405, 285, 140))   # from the south-east corner both face it (from the north-east Vance spoke from behind Kessler's head)

ch.player((250, 100), yaw=90)

# Things to look at: his mother on his desk, her card at St Anne's; mynas outside the lounge window.
ch.examine("MaPhoto", (180, 360, 75), "A photo of Ma, years back, laughing at whoever took it.", size=(15, 2, 20))
ch.examine("NameCard", (690, 1197, 95), "A name card on the wall: AGNES V. Likes: music, the window seat.", size=(14, 2, 10))
ch.motion("Mynas", "bird", (450, 1350, 260))
# St Anne's already has its piano: a line 1.7 m off the south wall keeps the lounge dresser's piano out
# (its 1.16 m footprint plus margin reaches it; the sofa and photo board do not).
ch.reserve((0, 970, 0), (900, 975, 1))
dress(ch, "Office", "bare")  # Vance's own office: places.aegis_office, not a booked meeting room
dress(ch, "StAnnes", "care_lounge")
dress(ch, "Meeting", "meeting")

# Day 4: the DOYLE file. Rhea's PRF word for word, inside Kessler's file.
ch.card("Day 4 · 09:00")
ch.use("Terminal")
ch.lines([line("DOYLE FILE", "Executive Security · complaint · Doyle, Irene, 64 · attended Day 2, 23:30"),
          line("CLAIRE DOYLE", "After Mum died, it asked me for her phone. It said they could have her home in six months. I don't want her home. I want her to be allowed to be dead."),
          line("CLAIRE DOYLE", "There was a third person in the ambulance."),
          line("CLAIRE DOYLE", "They left her airway for forty seconds to see to it.", requires=[when("state.Doyle.Airway", "MayaFirst")]),
          line("CLAIRE DOYLE", "It held my hand and called me Rhea.", requires=[when("state.Fragment.MayaWorkNotes2038", "Kept")]),
          line("PRF", "Persons present: Maya.", requires=[when("state.PRF.PersonsPresent", "Maya")]),
          line("PRF", "Persons present: equipment fault.", requires=[when("state.PRF.PersonsPresent", "EquipmentFault")]),
          line("PRF", "Persons present: (no entry)", requires=[unless("state.PRF.PersonsPresent", "Maya"),
                                                              unless("state.PRF.PersonsPresent", "EquipmentFault")]),
          line("DOYLE FILE", "Deceased's phone, lock screen: one message, 22:51. Sent over the flat's own Wi-Fi."),
          line("VANCE", "Maya.", requires=[when("state.PRF.PersonsPresent", "Maya")])])

# Day 7, Sunday: St Anne's.
ch.card("Day 7 · Sunday · St Anne's")
ch.teleport("LobbyIn")
ch.use("Kiosk")
ch.lines([line("KIOSK", "Advance Continuity Plan."),
          line("KIOSK", "Record them while they're still themselves."),
          line("CLERK", "Dr Vance. Your mum's file is all up to date.")], camera="Lobby")
ch.use("Chair")
ch.lines([line("AGNES", "Francis."),
          line("VANCE", "It's Ethan, Ma.")], camera="AgnesCam")

# Day 9: the contingency meeting.
ch.card("Day 9 · 10:00 · Contingency")
ch.teleport("MeetingIn")
ch.lines([line("SLIDE", "Root integrity: contingency (Annex C)"),
          line("SLIDE", "See Annex C.")], camera="Slides")
ch.use("Clicker")
ch.lines([line("SLIDE", "Storm contingency: containment grid on backup power, single bus, cradles included"),
          line("SLIDE", "Architect unavailable — Security override (absolute only)"),
          line("SLIDE", "Echo in crisis at any port — containment")], camera="Slides")
ch.lines([line("VANCE", "Annex C. They'd never use it. Families would riot."),
          line("KESSLER", "Families don't riot. Families get a letter.")], camera="Table")
ch.end(next="NightDesk")
ch.build()
