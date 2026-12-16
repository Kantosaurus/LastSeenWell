# Chapter 15 · Row Six (Act III, Vance, Days 18-24 and 28). Keel sessions 2-4.
# Source: vault narrative/Act III - The Convergence.md (Vance run-up); mechanics/Corporate Defiance.md (Keel);
# GDD synergy-mechanic.md Formula 5 (caught: Lockdown and day <= 20, or that day's terminal Locked).
# Keel count: Day 14 (Ch10b, key state.Keel.SessionDay14) plus three chances here; three uncaught = built.
# Tracked as misses: the first miss sets state.Keel.Missed, a second sets state.Keel.Short.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

MISSED, SHORT = "state.Keel.Missed", "state.Keel.Short"


def miss(label, extra, effects, requires=()):
    """Two variants of a missed evening: the first miss, or the second (which leaves Keel short)."""
    return [opt(label, effects=effects + [fact(MISSED)], requires=list(requires) + [unless(MISSED)], **extra),
            opt(label, effects=effects + [fact(SHORT)], requires=list(requires) + [when(MISSED)], **extra)]


def session(day, caught=None):
    """Options for one evening: the lab, an empty booth on the Floor, or not tonight. caught: the condition
    under which a session that day is detected (the tell is shown before the choice)."""
    opts = []
    for place, label in (("Lab", "The lab"), ("Booth", "An empty booth on the Floor")):
        run = [fact(f"state.Keel.SessionDay{day}"), fact(f"scene.Ch15.Keel{day}", place), metric("CD", 5)]
        if caught is None:
            opts.append(opt(label, effects=run))
        else:
            opts.append(opt(label, effects=run, requires=[dict(caught, negate=True)]))
            opts += miss(label, {}, run + [fact("flag.PatchDetected"), fact(f"state.Keel.CaughtDay{day}")], [caught])
    return opts + miss("Not tonight", {}, [])


ch = Chapter("Ch15", "Chapter 15 · Row Six", pov="Vance", ambience="office")

# Vance's lab, with the review Floor through the north wall
ch.room("Lab", 0, 0, 800, 600, light="cold", floor="carpet", walls="white", place="aegis_lab")
ch.opening("Lab", "N", 100, 700)
ch.prop("Desk", (20, 200, 0), (100, 420, 74), "wood")
ch.prop("Monitor", (30, 270, 74), (50, 370, 130), "screen")
ch.thing("Memo", (110, 220, 76), "Read the memo", size=(20, 28, 2))
ch.thing("Keel19", (84, 260, 76), "Open KEEL", size=(25, 15, 2), mat="screen")
ch.thing("Keel22", (84, 300, 76), "Open KEEL", size=(25, 15, 2), mat="screen")
ch.thing("Keel24", (84, 340, 76), "Open KEEL", size=(25, 15, 2), mat="screen")
ch.thing("DryRun", (84, 390, 76), "Open the dry-run view", size=(25, 15, 2), mat="screen")
# the door lamp: green underneath, amber (Watched / terminal locked) and red (Lockdown) in front of it
ch.thing("LampGreen", (400, 3, 170), "", size=(10, 4, 10), mat="screen", enabled=False)
ch.thing("LampAmber", (400, 7, 170), "", size=(12, 4, 12), mat="sodium", enabled=False, hidden=True)
ch.thing("LampRed", (400, 11, 170), "", size=(14, 4, 14), mat="alarm", enabled=False, hidden=True)
ch.person("KesslerLab", (600, 250), yaw=180, hidden=True, body="quinn")
ch.camera("LabCam", (720, 80, 180), look_at=(200, 300, 100))

ch.room("Floor", 0, 600, 1400, 1600, light="cold", floor="carpet", walls="white", place="aegis_floor")   # an open-plan floor, 14 x 10 m
for k, (x, y) in enumerate((x, y) for x in (250, 700, 1150) for y in (850, 1350)):   # a 3 x 2 grid of office battens: two left the 14 x 10 m floor dim brown at 17:00
    ch.lamp((x, y, 240), kelvin=4800, intensity=6.0, radius=650, name=f"FloorBatten{k}")
ch.opening("Floor", "S", 100, 700)
for i, x in enumerate((250, 400, 550)):
    ch.prop(f"BoothDesk{i}", (x - 50, 870, 0), (x + 50, 940, 74), "wood")
    ch.prop(f"BoothScreen{i}", (x - 30, 920, 74), (x + 30, 935, 120), "dark")
ch.thing("Booth19", (250, 860, 76), "Sit at the empty booth", size=(25, 15, 2), mat="screen")
ch.thing("Booth22", (400, 860, 76), "Sit at the empty booth", size=(25, 15, 2), mat="screen")
ch.thing("Booth24", (550, 860, 76), "Sit at the empty booth", size=(25, 15, 2), mat="screen")
ch.prop("KesslerDesk", (1050, 910, 0), (1250, 980, 74), "wood")
ch.prop("PhotoScreen", (1170, 950, 74), (1230, 965, 120), "screen")
ch.thing("RowSix", (1100, 900, 90), "Look at her second monitor", size=(50, 4, 30), mat="screen")
ch.person("KesslerFloor", (1180, 1020), yaw=90, hidden=True, body="quinn")
ch.camera("FloorCam", (1350, 680, 170), look_at=(1150, 960, 120))

# St Anne's, Day 28
ch.room("StAnnes", 1500, 0, 2200, 600, light="warm", floor="floor", place="st_annes")
ch.window("StAnnes", "E", 150, 450, time="day", z0=100)   # sill over the handrail; on the open side: the north one looked across at the Floor set's bare wall, a flat blue slab
ch.prop("Armchair", (1820, 300, 0), (1900, 400, 45), "fabric")
ch.person("Agnes", (1860, 362), yaw=-90, body="quinn", pose="sit")   # in her armchair (it faces S): stood in it, she was cut off at the seat
ch.point("StAnnesDoor", (1640, 350), yaw=0)
ch.camera("AgnesCam", (2120, 120, 160), look_at=(1820, 330, 110))

ch.player((400, 300), yaw=180)

# ---- things to look at, life, and the places dressed ----
ch.examine("Whiteboard", (797, 300, 110), "Last week's batch count on the whiteboard. Wiped, still faintly there.",
           size=(2, 120, 80), mat="white")
ch.prop("SideTable", (1915, 310, 0), (1955, 360, 50), "wood")
ch.examine("BiscuitTin", (1935, 335, 50), "Her biscuit tin. Lighter than last Sunday.",
           size=(14, 14, 10), mat="red", shape="cylinder")
ch.walker("Reviewer", [(150, 1300), (1300, 1300), (1300, 1500)], body="quinn", speed=120, pause=6.0)  # a reviewer, daytime
dress(ch, "Lab", "lab")
dress(ch, "Floor", "office_floor")
dress(ch, "StAnnes", "care_lounge")

# ---- Day 18: questioned; Kessler at his side or the sealed lab; the memo ----
ch.card("Day 18 · 09:00")
ch.effect([fact(MISSED)], requires=[unless("state.Keel.SessionDay14")])
ch.lines([line("KESSLER", "The log has your badge at the key room. Oh-three-oh-two.", requires=[when("flag.Badge")], show=["KesslerLab"]),
          line("VANCE", "It was lent.", requires=[when("flag.Badge")]),
          line("", "From today she does not leave his side.", requires=[when("flag.Badge")], show=["LampAmber"]),
          line("KESSLER", "You're the key's custodian.", requires=[when("flag.Lockdown")], show=["KesslerLab"]),
          line("VANCE", "I am.", requires=[when("flag.Lockdown")]),
          line("KESSLER", "Whoever it was knew the floor.", requires=[when("flag.Lockdown")]),
          line("", "The lab is sealed to Day 20.", requires=[when("flag.Lockdown")], show=["LampRed"], hide=["KesslerLab"]),
          line("", "At five she checks her phone and goes to see someone.")], camera="LabCam")
ch.use("Memo", effects=[fact("scene.Ch15.Memo")])
ch.lines([line("SCREEN", "Echo in crisis at any port — containment. D. Kessler."),
          line("SCREEN", "Retrieval, unit 19: stalled by E. Vance. Logged.", requires=[when("state.Retrieval", "Stalled")])])

# ---- Keel, evening one (Day 19): Lockdown catches it ----
ch.card("Day 19 · 17:00")
ch.choice("An evening for Keel.", session(19, caught=when("flag.Lockdown")))
ch.use("Keel19", requires=[when("scene.Ch15.Keel19", "Lab")])
ch.use("Booth19", requires=[when("scene.Ch15.Keel19", "Booth")])

# ---- Keel, evening two (Day 22): the seal is off ----
ch.card("Day 22 · 17:00")
ch.choice("An evening for Keel.", session(22), hide=["LampRed"])
ch.use("Keel22", requires=[when("scene.Ch15.Keel22", "Lab")])
ch.use("Booth22", requires=[when("scene.Ch15.Keel22", "Booth")])

# ---- Day 24, Wednesday: row six ----
ch.card("Day 24 · Wednesday")
ch.use("RowSix", show=["KesslerFloor"], effects=[fact("scene.Ch15.RowSix")])
ch.lines([line("SCREEN", "Row six · father · Jacinto · licensee-scheduled rollback"),
          line("KESSLER", "He works out where she is about every third week. Then he sits by the window. I have him put back."),
          line("VANCE", "Does he know?"),
          line("KESSLER", "He's happy."),
          line("KESSLER", "You've got one waiting too.")], camera="FloorCam")

# ---- Keel, evening three (Day 24): Rhea's alert locks his terminal (Rule B: hid Maya and not Steady) ----
ch.lines([line("SCREEN", "Login · terminal locked · Aegis support alert, unit 19")],
         effects=[fact("state.MedicalAlert.Day24"), fact("state.Terminal.Day24", "Locked")],
         requires=[unless("flag.Trusted"), band("FMS", "Steady", negate=True)], show=["LampAmber"])
ch.choice("Five o'clock. An evening for Keel.", session(24, caught=when("state.Terminal.Day24", "Locked")))
ch.use("Keel24", requires=[when("scene.Ch15.Keel24", "Lab")])
ch.use("Booth24", requires=[when("scene.Ch15.Keel24", "Booth")])

# ---- Day 28, Sunday: the KEEL slot; Agnes; the order ----
ch.card("Day 28 · Sunday")
ch.use("DryRun")
ch.lines([line("SCREEN", "KEEL · build quarantined", requires=[when("flag.PatchDetected")]),
          line("SCREEN", "KEEL · ready", requires=[unless("flag.PatchDetected"), band("CD", "Defiant")]),
          line("SCREEN", "KEEL · build incomplete · unsigned", requires=[unless("flag.PatchDetected"), band("CD", "Defiant", negate=True)])],
         effects=[fact("state.Keel.Built")], requires=[unless(SHORT)])
ch.lines([line("SCREEN", "KEEL · build quarantined", requires=[when("flag.PatchDetected")]),
          line("SCREEN", "KEEL · build incomplete", requires=[unless("flag.PatchDetected")])], requires=[when(SHORT)])
# Keel Ready = three uncaught sessions and CD Defiant (GDD Formula 4). The GDD evaluates it at the fix (Ch21);
# no CD moves between here and then, so it is set here too. Ch21 can re-derive it from state.Keel.Built.
ch.effect([fact("flag.KeelReady")], requires=[unless(SHORT), band("CD", "Defiant")])
ch.teleport("StAnnesDoor", hide=["KesslerLab"])
ch.choice("“Francis.”", [opt("Correct her", reply="It's Ethan, Ma."), opt("Say nothing")], camera="AgnesCam")
ch.phone("D. Kessler", [line("D. Kessler", "Day 29, 20:30, control room B1.")])
ch.end(next="Ch16")
ch.build()
