import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chapter_kit import *
from sets import dress

# Ch20 · The Last Lesson. Julian, Days 24-28. Vault: Act III (Julian 4-7: Wren, the getai, the last lesson,
# the burner), characters/Leo.md ("The burner"), Resonance Triggers (voice-memo gap line, Day 27).
ch = Chapter("Ch20", "Chapter 20 · The Last Lesson", pov="Julian", ambience="room")

LOG_KEPT = [when("state.PhoneLog", "Kept")]

# ---- set 1: the flat
ch.room("Flat", 0, 0, 700, 500, floor="floor", walls="paint", light="warm", place="leo_living")
ch.window("Flat", "S", 300, 500, time="day")
ch.prop("Piano", (20, 300, 0), (180, 480, 130), "dark")
ch.prop("Table", (300, 60, 0), (480, 220, 74), "wood")
ch.prop("FruitBowl", (370, 120, 74), (410, 160, 90), "white")
ch.prop("Shelf", (580, 460, 0), (700, 500, 90), "wood")
ch.prop("Radio", (600, 470, 90), (660, 500, 110), "dark")
ch.prop("Sofa", (40, 8, 0), (240, 98, 85), "fabric")           # under the south wall, facing the piano
ch.prop("Rug", (60, 110, 0), (260, 250, 1), "red")
ch.person("LeoF", (240, 300), yaw=90, hidden=True)
ch.person("LeoT", (390, 250), yaw=-90, hidden=True)
ch.thing("Phone", (466, 100, 76), "Answer", size=(8, 15, 1), mat="screen")
ch.thing("Keys", (200, 390, 75), "Play the twelve bars", size=(20, 120, 4), mat="white")
ch.point("FlatIn", (600, 400), yaw=180)
ch.camera("PianoCam", (120, 250, 145), look_at=(230, 390, 115))   # off the piano's end, back across the keys at Julian and Leo (from 420, 420 Julian's back hid the piano)
ch.camera("TableCam", (560, 330, 160), look_at=(390, 200, 100))

# ---- set 2: the getai in the estate car park (front row left empty for the dead)
ch.ground("CarPark", 1500, 0, 2700, 1000, mat="asphalt", place="leo_carpark")
ch.prop("Stage", (2300, 300, 0), (2700, 700, 100), "dark")
M = "/Game/Custom/Models"                                                # the deck's skirt and footlights are in its model
for k, y in enumerate((300, 675)):                                       # a truss goalpost over the front, PAR cans on it
    ch.prop(f"Stage_Truss{k}", (2300, y, 100), (2325, y + 25, 450), "metal", f"{M}/lsw_truss_tower/!")
ch.prop("Stage_TrussTop", (2300, 300, 450), (2325, 700, 475), "metal", f"{M}/lsw_truss/@90!")
for k in range(5):
    y, lens = 360 + 70 * k, "ledpink" if k % 2 else "ledblue"
    ch.prop(f"Stage_Can{k}", (2300, y - 11, 418), (2330, y + 11, 450), lens, f"{M}/lsw_par_can/@90!#Lens={lens}")
# red plastic chairs in rows 0.9 m apart, a 0.85 m aisle up the middle to the empty front-row chair
from sets_a import _model, _sq
for x, ys in ((2170, (370, 430, 570, 630)), (2080, (310, 370, 430, 570, 630, 690)), (1990, (310, 370, 430, 570, 630, 690)),
              (1900, (370, 430, 570, 630))):
    for y in ys:
        lo, hi, mat, shape = _model("monobloc", _sq(x, y, 58, 58), "E")
        ch.prop(f"Seat{x}_{y}", lo, hi, "red", shape + "#red")
ch.prop("KerbStone", (1500, 960, 0), (2700, 1000, 15), "concrete")
ch.person("Singer", (2500, 500, 100), yaw=180, body="quinn")   # on the deck: at 0 she stood inside the stage to her chest
ch.prop("Stage_Backdrop", (2680, 300, 100), (2700, 700, 420), "backcloth", shape="/Game/Custom/Models/lsw_getai_backdrop/")   # the lit backcloth every getai stage has: tools/blender/getai_backdrop.py
for k, y in enumerate((310, 630)):                                            # a speaker stack each side
    ch.prop(f"Stage_Speaker{k}", (2620, y, 100), (2675, y + 60, 230), "dark", shape="/Game/Custom/Models/lsw_speaker/")   # tools/blender/speaker.py
ch.lamp((2450, 500, 380), kelvin=2400, intensity=10.0, radius=700, name="StageWash")
ch.person("Auntie", (2068, 430), yaw=0, body="quinn", pose="sit")   # seated in the second row, by the aisle
ch.person("Friend", (1978, 630), yaw=0, body="quinn", pose="sit")
ch.person("LeoG", (1650, 640), yaw=0)
ch.thing("FrontChair", (2170, 500, 45), "Take the empty chair", size=(40, 40, 10), mat="red", look=("monobloc", "E", "red"))
ch.thing("Kerb", (2000, 940, 15), "Sit on the kerb", size=(60, 30, 5), mat="concrete")
ch.point("GetaiIn", (1600, 500), yaw=0)
ch.camera("GetaiCam", (1750, 250, 180), look_at=(2150, 500, 90))

# ---- set 3: the void deck and its burner, seen from the walkway
ch.ground("VoidDeck", 0, 1500, 1200, 2300, mat="concrete", place="leo_voiddeck")
ch.sky("night")
ch.prop("Burner", (556, 1656, 0), (644, 1744, 110), "metal", shape="/Game/Custom/Models/lsw_burner/")   # tools/blender/burner.py, 1:1
ch.lamp((600, 1700, 130), kelvin=1900, intensity=4.0, radius=450, name="BurnerGlow")   # the flames over the rim (inside it, the rim cut hard orange bands across Leo)
ch.motion("BurnerFlicker", "flicker", (600, 1700, 130), light="BurnerGlow", rate=12, sound="amb_fire")
ch.prop("RailW", (0, 2200, 0), (550, 2210, 100), "metal")
ch.prop("RailE", (650, 2200, 0), (1200, 2210, 100), "metal")
ch.person("LeoB", (600, 1610), yaw=90)
ch.thing("BurnerSide", (600, 1770, 60), "Go down to him", size=(40, 20, 20), mat="metal")
ch.point("WalkwayIn", (600, 2260), yaw=-90)
ch.camera("BurnerCam", (760, 2150, 220), look_at=(600, 1680, 60))
ch.player((600, 100), yaw=180)

# ---- his eye, dressing (the Farewell card stays on Leo's fridge from Day 2: Act I)
ch.prop("Fridge", (635, 160, 0), (700, 230, 180), "white")
ch.examine("FarewellCard", (632, 195, 130), "The Farewell card on the fridge. Day 29, 22:30. Special requests: piano.",
           size=(2, 15, 20), mat="white")
ch.examine("Music", (100, 340, 131), "Leo's music on the lid. Bar twelve is the only bar with no pencil on it.", size=(30, 40, 2))
ch.examine("TearOff", (3, 150, 140), "The tear-off calendar. The pad is thin enough to bend now.", size=(2, 30, 40))
dress(ch, "Flat", "hdb_living", margin=25)   # a small flat full of story: 60 cm left it a piano and a table
dress(ch, "CarPark", "getai")
dress(ch, "VoidDeck", "void_deck")

# ---- Day 25: Wren's call (Relay only)
ch.card("Day 25", requires=[when("flag.Relay")])
ch.use("Phone", requires=[when("flag.Relay")])
ch.lines([line("WREN", "The nurse from the induction case. When's she going on a port?"),
          line("JULIAN", "I don't know."),
          line("WREN", "You'll tell me if you hear.", pause=1.5)], requires=[when("flag.Relay")])

# ---- Day 25, evening: the getai
ch.card("Day 25 · Evening · The getai")
ch.teleport("GetaiIn")
ch.choice("", [opt("Take a front-row chair", goto="chair", effects=[fact("scene.Ch20.Getai", "Chair")]),
               opt("Sit on the kerb", goto="kerb", effects=[fact("scene.Ch20.Getai", "Kerb")])], camera="GetaiCam")
ch.label("chair")
ch.use("FrontChair")
ch.lines([line("AUNTIE", "Eh, that one cannot."), line("HER FRIEND", "Let him sit. He's one of them.", pause=2)],
         camera="GetaiCam")
ch.lines([line("LEO", "(Walking home.) He'd never have sat there."), line("JULIAN", "It was the only empty one.")])
ch.goto("lesson")
ch.label("kerb")
ch.use("Kerb")
ch.lines([line("LEO", "(He hums the twelve bars under the singer, and stops where you stop.)", pause=2)], camera="GetaiCam")

# ---- Day 27: the last lesson
ch.label("lesson")
ch.card("Day 27 · The last lesson")
ch.teleport("FlatIn", show=["LeoF"])
ch.use("Keys")
ch.lines([line("LEO", "(Bar eleven. Your hands shake. His hand covers yours on the keys until it passes.)", pause=11),
          line("JULIAN", "(You stop on the first chord of bar twelve.)")], camera="PianoCam")
ch.lines([line("LEO", "You used to wait outside the hall. You don't remember the—"), line("JULIAN", "Tell me.", pause=2)],
         camera="PianoCam", requires=[when("scene.Ch01.VoiceMemo", "Calibrated")])

# ---- Day 28, Sunday: the Cancel link, the burner, "I'll drive."
ch.card("Day 28 · Sunday")
ch.lines([line("LEO'S PHONE", "Cancel your Farewell Session before 23:00 and your loved one will be restored to onboarding.", show=["LeoT"]),
          line("LEO", "(He closes it.)", pause=1.5),
          line("LEO", "(He takes the form from under the fruit bowl, and goes down.)")], camera="TableCam", hide=["LeoF"])
ch.teleport("WalkwayIn", hide=["LeoT"])
ch.lines([line("LEO", "(At the void-deck burner he burns paper for the original Julian. The first time.)"),
          line("LEO", "(The reset form goes in with it.)", pause=2)], camera="BurnerCam",
         effects=[fact("state.ResetForm", "Burned")])
ch.choice("", [opt("Go down", goto="down", effects=[fact("scene.Ch20.Burner", "Down")]),
               opt("Stay on the walkway", goto="upstairs", effects=[fact("scene.Ch20.Burner", "Walkway")])])
ch.label("down")
ch.use("BurnerSide")
ch.choice("", [opt("Raise the phone log", goto="raise"), opt("Keep it for the drive", goto="upstairs")], requires=LOG_KEPT)
ch.goto("upstairs")
ch.label("raise")
ch.lines([line("JULIAN", "There's a phone log. The term-end concert.", pause=2),
          line("LEO", "(His eyes on the burner.) You turned it up. I turned it off.", pause=3)], camera="BurnerCam",
         effects=[fact("state.Burner.RaisedLog")])
ch.label("upstairs")
ch.teleport("FlatIn", show=["LeoT"])
ch.lines([line("RADIO", "...a storm warning is in effect from tomorrow evening..."),
          line("LEO", "I'll drive.", pause=1.2),
          line("JULIAN", "You don't drive in rain.", pause=1.5),
          line("LEO", "I know.", pause=3)], camera="TableCam")
ch.end(next="Ch21")
ch.build()
