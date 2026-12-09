"""Build /Game/Maps/NightDesk (greybox): the Floor at night, booth 14, the pantry. Re-runnable.

Chapter 1 after the prologue (design/gdd/chapter-and-scene-flow.md running order: prologue -> ch09
The Night Desk). Content: vault design/Julian Hacking Puzzles.md, "The booth", "The stamp", "The
pantry", and the prototype slice's fragments. Julian and Vance are their MetaHumans; Faizal is his own MetaHuman.
Floor: X 0..1200, Y 0..800, Z 0..300. Pantry (reached by a cut): X 1400..1800, Y 0..400.
"""
import unreal
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chapter_kit import cast_class, spawn_cast  # noqa: E402

LEVEL = "/Game/Maps/NightDesk"
MAT_DIR = "/Game/Prologue/Materials"
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
CYLINDER = unreal.load_asset("/Engine/BasicShapes/Cylinder")

tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

M_SURFACE = unreal.load_asset(f"{MAT_DIR}/M_Surface")
M_TILE = unreal.load_asset(f"{MAT_DIR}/M_Tile")


def instance(name, parent, vectors=None, scalars=None):
    path = f"{MAT_DIR}/{name}"
    mi = unreal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(
        name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    eal.save_asset(path)
    return mi


CARPET = instance("MI_OfficeCarpet", M_TILE, {"TileColor": (0.10, 0.11, 0.12, 1), "GroutColor": (0.08, 0.09, 0.1, 1)}, {"TileSize": 50.0, "TileRoughness": 0.95})
OFFICE_WALL = instance("MI_OfficeWall", M_SURFACE, {"Color": (0.42, 0.44, 0.45, 1)}, {"Roughness": 0.85})
PARTITION = instance("MI_Partition", M_SURFACE, {"Color": (0.20, 0.24, 0.27, 1)}, {"Roughness": 0.95})
DESK = instance("MI_Desk", M_SURFACE, {"Color": (0.55, 0.55, 0.53, 1)}, {"Roughness": 0.5})
SCREEN = instance("MI_ReviewScreen", M_SURFACE, {"Color": (0, 0, 0, 1), "Emissive": (0.25, 0.32, 0.30, 1)}, {"Roughness": 0.2})
KEYDOOR = instance("MI_KeyRoomDoor", M_SURFACE, {"Color": (0.18, 0.18, 0.2, 1)}, {"Roughness": 0.4, "Metallic": 0.7})
READER = instance("MI_ReaderRed", M_SURFACE, {"Color": (0, 0, 0, 1), "Emissive": (6, 0.2, 0.15, 1)})
CEILING = unreal.load_asset(f"{MAT_DIR}/MI_Ceiling")
MUG = unreal.load_asset(f"{MAT_DIR}/MI_Mug")
WOOD = unreal.load_asset(f"{MAT_DIR}/MI_Worktop")
CUPBOARD = unreal.load_asset(f"{MAT_DIR}/MI_Cupboard")
TEH = instance("MI_TehTarik", M_SURFACE, {"Color": (0.62, 0.45, 0.3, 1)}, {"Roughness": 0.3})

if eal.does_asset_exist(LEVEL):
    world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
    for a in actors.get_all_level_actors():
        actors.destroy_actor(a)
else:
    levels.new_level(LEVEL)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def place(a, label, folder):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def box(label, lo, hi, mat, folder="Floor", mesh=CUBE):
    lo, hi = unreal.Vector(*lo), unreal.Vector(*hi)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, (lo + hi) * 0.5, unreal.Rotator())
    a.static_mesh_component.set_static_mesh(mesh)
    a.set_actor_scale3d((hi - lo) * 0.01)
    a.static_mesh_component.set_material(0, mat)
    return place(a, label, folder)


def rect_light(label, loc, folder, intensity, kelvin, w=120.0, h=20.0):
    a = actors.spawn_actor_from_class(unreal.RectLight, unreal.Vector(*loc), unreal.Rotator(pitch=-90))
    c = a.rect_light_component
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", kelvin)
    c.set_editor_property("source_width", w)
    c.set_editor_property("source_height", h)
    c.set_editor_property("attenuation_radius", 900.0)
    return place(a, label, folder)


def camera(label, loc, look_at, folder, focal=28.0):
    loc, look_at = unreal.Vector(*loc), unreal.Vector(*look_at)
    rot = unreal.MathLibrary.find_look_at_rotation(loc, look_at)
    a = actors.spawn_actor_from_class(unreal.CineCameraActor, loc, rot)
    cc = a.get_cine_camera_component()
    fb = cc.get_editor_property("filmback")
    fb.set_editor_property("sensor_width", 36.0)
    fb.set_editor_property("sensor_height", 20.25)
    cc.set_editor_property("filmback", fb)
    cc.set_editor_property("current_focal_length", focal)
    fs = cc.get_editor_property("focus_settings")
    fs.set_editor_property("manual_focus_distance", (look_at - loc).length())
    cc.set_editor_property("focus_settings", fs)
    return place(a, label, folder)


# ---------- the Floor (L2), night ----------
box("Floor", (-10, -10, -10), (1210, 810, 0), CARPET)
box("Ceiling", (-10, -10, 300), (1210, 810, 310), CEILING)
box("Wall_W", (-10, -10, 0), (0, 810, 300), OFFICE_WALL)
box("Wall_E", (1200, -10, 0), (1210, 810, 300), OFFICE_WALL)
box("Wall_S", (-10, -10, 0), (1210, 0, 300), OFFICE_WALL)
box("Wall_N", (-10, 800, 0), (1210, 810, 300), OFFICE_WALL)
for i, x in enumerate((340, 560, 780)):
    n = 12 + i
    box(f"Booth{n}_Partition_L", (x, 640, 0), (x + 6, 800, 140), PARTITION)
    box(f"Booth{n}_Partition_R", (x + 214, 640, 0), (x + 220, 800, 140), PARTITION)
    box(f"Booth{n}_Desk", (x + 6, 700, 72), (x + 214, 800, 76), DESK)
    box(f"Booth{n}_Screen", (x + 60, 770, 90), (x + 160, 774, 150), SCREEN)
box("KeyRoom_Door", (1196, 450, 0), (1200, 540, 210), KEYDOOR)
box("KeyRoom_Reader", (1194, 555, 110), (1196, 563, 122), READER)
for x in (300, 700, 1000):
    rect_light(f"Fluorescent_{x}", (x, 500, 296), "Floor", 4.0, 5600.0)

julian_start = (120, 160, 92)
booth = actors.spawn_actor_from_class(unreal.Interactable, unreal.Vector(890, 660, 0), unreal.Rotator())
booth.set_editor_property("verb", unreal.Text("Sit at booth 14"))
booth.set_editor_property("prompt_offset", unreal.Vector(0, 40, 110))
booth.set_editor_property("fact", "scene.NightDesk.SatAtBooth")
place(booth, "Booth14", "Floor")
booth_cam = camera("BoothCamera", (890, 560, 165), (890, 772, 118), "Floor", 30.0)

# ---------- the pantry, 02:40 ----------
P = "Pantry"
box("Pantry_Floor", (1390, -10, -10), (1810, 410, 0), CARPET, P)
box("Pantry_Ceiling", (1390, -10, 260), (1810, 410, 270), CEILING, P)
box("Pantry_Wall_W", (1390, -10, 0), (1400, 410, 260), OFFICE_WALL, P)
box("Pantry_Wall_E", (1800, -10, 0), (1810, 410, 260), OFFICE_WALL, P)
box("Pantry_Wall_N", (1390, 400, 0), (1810, 410, 260), OFFICE_WALL, P)
box("Pantry_Wall_S_A", (1390, -10, 0), (1500, 0, 260), OFFICE_WALL, P)
box("Pantry_Wall_S_B", (1600, -10, 0), (1810, 0, 260), OFFICE_WALL, P)
box("Pantry_Counter", (1520, 340, 0), (1800, 400, 88), CUPBOARD, P)
box("Pantry_Worktop", (1516, 336, 88), (1800, 400, 92), WOOD, P)
box("Coffee", (1596, 352, 92), (1604, 360, 102), MUG, P, CYLINDER)
teh1 = box("TehTarik_1", (1536, 352, 92), (1543, 359, 105), TEH, P, CYLINDER)
rect_light("Pantry_Light", (1600, 200, 256), P, 5.0, 4300.0, 80.0, 20.0)
pantry_spot = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(1600, 300, 92), unreal.Rotator(yaw=-90))
place(pantry_spot, "PantrySpot", P)
pantry_cam = camera("PantryCamera", (1760, 90, 165), (1560, 260, 140), P, 24.0)
vance = place(spawn_cast(actors, "Vance", "Vance", unreal.Vector(1530, 150, 0), unreal.Rotator(yaw=30),
                         unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")), "Vance", P)
faizal = place(spawn_cast(actors, "Faizal", "Faizal", unreal.Vector(1550, 30, 0), unreal.Rotator(yaw=60),
                          unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")), "Faizal", P)

# ---------- Julian (stand-in), and the director ----------
L = "Logic"
julian = actors.spawn_actor_from_class(unreal.EveningCharacter, unreal.Vector(*julian_start), unreal.Rotator(yaw=30))
julian.set_editor_property("meta_human_class", cast_class("Julian"))
julian.set_editor_property("locomotion", unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run"))
julian.set_editor_property("walk_speed", 140.0)
julian.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.PLAYER0)
place(julian, "Julian", L)


def clip(number, unit, text, ref, consistent=True, inconsistent=True, fact=""):
    c = unreal.ReviewClip()
    c.set_editor_property("number", number)
    c.set_editor_property("unit", unreal.Text(unit))
    c.set_editor_property("clip", unreal.Text(text))
    c.set_editor_property("reference", unreal.Text(ref))
    c.set_editor_property("consistent_allowed", consistent)
    c.set_editor_property("inconsistent_allowed", inconsistent)
    c.set_editor_property("fact", fact)
    return c


def line(speaker, text, pause=0.8, reveal=None, hide=None):
    l = unreal.SpokenLine()
    l.set_editor_property("speaker", unreal.Text(speaker))
    l.set_editor_property("text", unreal.Text(text))
    l.set_editor_property("pause", pause)
    if reveal:
        l.set_editor_property("reveal", reveal)
    if hide:
        l.set_editor_property("hide", hide)
    return l


hum = actors.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(600, 400, 150), unreal.Rotator())
hum.get_component_by_class(unreal.AudioComponent).set_sound(unreal.load_asset("/Game/Audio/amb_office"))
hum.get_component_by_class(unreal.AudioComponent).set_editor_property("volume_multiplier", 0.7)
place(hum, "Ambience", L)

director = actors.spawn_actor_from_class(unreal.NightDeskDirector, unreal.Vector(600, 400, 250), unreal.Rotator())
place(director, "NightDeskDirector", L)
director.set_editor_property("player", julian)
director.set_editor_property("booth", booth)
director.set_editor_property("booth_camera", booth_cam)
director.set_editor_property("pantry_camera", pantry_cam)
director.set_editor_property("pantry_spot", pantry_spot)
director.set_editor_property("hidden_until_pantry", [vance, faizal, teh1])
director.set_editor_property("opening_card", unreal.Text("Day 9 · 22:00"))
director.set_editor_property("pantry_card", unreal.Text("Day 10 · 02:40"))
director.set_editor_property("end_card", unreal.Text("08:14"))
director.set_editor_property("next_level", "Ch09b")  # the rest of chapter 9
director.set_editor_property("music", "mus_julian")  # Julian's piece of the score (Scripts/chapter_kit.py MUSIC)
director.set_editor_property("clips", [
    clip(6, "wife · Jacinto", '> 00:07   (laughs) "Oh, that\'s good. Say it again."',
         '[family interview: husband]  "She never laughed at my jokes. Not in thirty years."', fact="state.NightDesk.Stamp.Laugh"),
    clip(11, "father · row six", '> 00:03   "Has my daughter been told?"',
         "[recorded as he was before his wife died]", fact="state.NightDesk.Stamp.RowSix"),
    clip(17, "husband · unit 27", "> 00:12   the radio · the wet bend · rain on the glass",
         '[family interview: Leo]  "Singing. Our song."', fact="state.NightDesk.Stamp.Unit27"),
    clip(23, "M-0419 · induction case", '> 00:05   "Somebody ring Rhea. She\'s on shift."',
         "[her own medical record]  stroke, 21:52", inconsistent=False),
    clip(24, "M-0419", '> 00:02   "She\'s not finished."', "", consistent=False, inconsistent=False),
])
director.set_editor_property("pantry_lines", [
    line("VANCE", "What's that you're humming?", 2.0, reveal=vance),
    line("JULIAN", "Something my husband wrote.", 1.2),
    line("FAIZAL", "That's Dr Vance, abang. The architect.", 3.0, reveal=faizal, hide=vance),
])

unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
print("NIGHTDESK built:", LEVEL, "clips", len(director.get_editor_property("clips")))
