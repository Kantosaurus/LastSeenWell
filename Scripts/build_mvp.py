"""Build the MVP's last two maps (greybox; re-runnable):
  /Game/Maps/Floor0814   ch10, Vance, Day 10, 08:14: the batch console.
  /Game/Maps/Kitchen0740 ch11, Rhea, Day 11, 07:40: two mugs, or one.
Specs: design/gdd/synergy-mechanic.md Rule 13, symbiosis-tracker.md, chapter-and-scene-flow.md.
Vance and Rhea are their MetaHumans; Maya (her Echo) is Maya's own MetaHuman ("Mum").
"""
import unreal
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chapter_kit import cast_class, spawn_cast  # noqa: E402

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
LOCOMOTION = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run")
IDLE = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")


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


CARPET = unreal.load_asset(f"{MAT_DIR}/MI_OfficeCarpet")
OFFICE_WALL = unreal.load_asset(f"{MAT_DIR}/MI_OfficeWall")
DESK = unreal.load_asset(f"{MAT_DIR}/MI_Desk")
SCREEN = unreal.load_asset(f"{MAT_DIR}/MI_ReviewScreen")
CEILING = unreal.load_asset(f"{MAT_DIR}/MI_Ceiling")
MUG = unreal.load_asset(f"{MAT_DIR}/MI_Mug")
TEA = unreal.load_asset(f"{MAT_DIR}/MI_Tea")
WOOD = unreal.load_asset(f"{MAT_DIR}/MI_Worktop")
CUPBOARD = unreal.load_asset(f"{MAT_DIR}/MI_Cupboard")
KETTLE = unreal.load_asset(f"{MAT_DIR}/MI_Kettle")
FLAT_FLOOR = unreal.load_asset(f"{MAT_DIR}/MI_FlatFloor")
PAINT = unreal.load_asset(f"{MAT_DIR}/MI_FlatWall")
MORNING = instance("MI_MorningWindow", M_SURFACE, {"Color": (0, 0, 0, 1), "Emissive": (2.2, 2.4, 2.6, 1)}, {"Roughness": 0.5})
GLASS_WALL = instance("MI_OfficeGlass", M_SURFACE, {"Color": (0.05, 0.06, 0.07, 1)}, {"Roughness": 0.1, "Metallic": 0.5})
TABLE = instance("MI_KitchenTable", M_SURFACE, {"Color": (0.42, 0.3, 0.2, 1)}, {"Roughness": 0.55})


def open_level(path):
    if eal.does_asset_exist(path):
        world = unreal.EditorLoadingAndSavingUtils.load_map(path)
        for a in actors.get_all_level_actors():
            actors.destroy_actor(a)
        return world
    levels.new_level(path)
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def place(a, label, folder):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def box(label, lo, hi, mat, folder, mesh=CUBE):
    lo, hi = unreal.Vector(*lo), unreal.Vector(*hi)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, (lo + hi) * 0.5, unreal.Rotator())
    a.static_mesh_component.set_static_mesh(mesh)
    a.set_actor_scale3d((hi - lo) * 0.01)
    a.static_mesh_component.set_material(0, mat)
    return place(a, label, folder)


def room(prefix, w, d, h, floor, wall, ceiling, folder):
    box(f"{prefix}_Floor", (-10, -10, -10), (w + 10, d + 10, 0), floor, folder)
    box(f"{prefix}_Ceiling", (-10, -10, h), (w + 10, d + 10, h + 10), ceiling, folder)
    box(f"{prefix}_Wall_W", (-10, -10, 0), (0, d + 10, h), wall, folder)
    box(f"{prefix}_Wall_E", (w, -10, 0), (w + 10, d + 10, h), wall, folder)
    box(f"{prefix}_Wall_S", (-10, -10, 0), (w + 10, 0, h), wall, folder)


def light(cls, label, loc, rot, folder, intensity, kelvin):
    a = actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    c = a.get_component_by_class(unreal.LightComponent)
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", kelvin)
    return place(a, label, folder)


def camera(label, loc, look_at, folder, focal=30.0):
    loc, look_at = unreal.Vector(*loc), unreal.Vector(*look_at)
    a = actors.spawn_actor_from_class(unreal.CineCameraActor, loc, unreal.MathLibrary.find_look_at_rotation(loc, look_at))
    cc = a.get_cine_camera_component()
    fb = cc.get_editor_property("filmback")
    fb.set_editor_property("sensor_width", 36.0)
    fb.set_editor_property("sensor_height", 20.25)
    cc.set_editor_property("filmback", fb)
    cc.set_editor_property("current_focal_length", focal)
    return place(a, label, folder)


def ambience(name, loc):
    a = actors.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(*loc), unreal.Rotator())
    a.get_component_by_class(unreal.AudioComponent).set_sound(unreal.load_asset(f"/Game/Audio/{name}"))
    a.get_component_by_class(unreal.AudioComponent).set_editor_property("volume_multiplier", 0.7)
    return place(a, "Ambience", "Logic")


def player(label, loc, yaw, speed=120.0):
    a = actors.spawn_actor_from_class(unreal.EveningCharacter, unreal.Vector(*loc), unreal.Rotator(yaw=yaw))
    a.set_editor_property("meta_human_class", cast_class(label))  # Vance, Rhea: the poster MetaHumans
    a.set_editor_property("locomotion", LOCOMOTION)
    a.set_editor_property("walk_speed", speed)
    a.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.PLAYER0)
    return place(a, label, "Logic")


def interactable(label, folder, loc, verb, hold=0.0, mesh=None, scale=(1, 1, 1), mat=None, fact="", prompt=(0, 0, 20)):
    a = actors.spawn_actor_from_class(unreal.Interactable, unreal.Vector(*loc), unreal.Rotator())
    m = a.get_component_by_class(unreal.StaticMeshComponent)
    if mesh:
        m.set_static_mesh(mesh)
        a.set_actor_scale3d(unreal.Vector(*scale))
        if mat:
            m.set_material(0, mat)
    a.set_editor_property("verb", unreal.Text(verb))
    a.set_editor_property("hold_time", hold)
    a.set_editor_property("fact", fact)
    a.set_editor_property("prompt_offset", unreal.Vector(*prompt))
    return place(a, label, folder)


# =========================== ch10: Vance, 08:14 ===========================
world = open_level("/Game/Maps/Floor0814")
F = "Office"
room("Office", 900, 700, 300, CARPET, OFFICE_WALL, CEILING, F)
box("Office_Wall_N_Glass", (-10, 700, 0), (910, 710, 300), GLASS_WALL, F)
box("Office_Window", (896, 120, 90), (900, 600, 260), MORNING, F)
box("Console_Desk", (520, 520, 72), (780, 640, 76), DESK, F)
box("Console_Screen_L", (560, 620, 90), (650, 624, 160), SCREEN, F)
box("Console_Screen_R", (655, 620, 90), (745, 624, 160), SCREEN, F)
box("Console_Leg", (640, 560, 0), (660, 600, 72), DESK, F)
light(unreal.RectLight, "Morning", (880, 360, 180), (0, 180, 0), F, 30.0, 6500.0)
light(unreal.RectLight, "Office_Ceiling", (450, 350, 296), (-90, 0, 0), F, 5.0, 5000.0)
console = interactable("Console", F, (650, 500, 0), "Sit at the console", fact="scene.Floor0814.AtConsole", prompt=(0, 60, 110))
cam = camera("ConsoleCamera", (650, 420, 160), (650, 622, 125), F, 32.0)
vance = player("Vance", (120, 120, 92), 40.0)
ambience("amb_office", (450, 350, 150))
d = actors.spawn_actor_from_class(unreal.Floor0814Director, unreal.Vector(450, 350, 250), unreal.Rotator())
place(d, "Floor0814Director", "Logic")
for k, v in {"player": vance, "focus": console, "console_camera": cam,
             "opening_card": unreal.Text("Day 10 · 08:14"), "tracker_button": unreal.Text("Play"),
             "chapter_title": unreal.Text("Chapter 10 · The Row"), "music": "mus_vance",
             "next_level": "Ch10b"}.items():
    d.set_editor_property(k, v)
unreal.EditorLoadingAndSavingUtils.save_map(world, "/Game/Maps/Floor0814")
print("MVP built: Floor0814")

# =========================== ch11: Rhea, 07:40 ===========================
world = open_level("/Game/Maps/Kitchen0740")
K = "Kitchen"
room("Kitchen", 600, 450, 250, FLAT_FLOOR, PAINT, CEILING, K)
box("Kitchen_Wall_N", (-10, 450, 0), (610, 460, 250), PAINT, K)
box("Kitchen_Window", (596, 120, 110), (600, 330, 210), MORNING, K)
box("Counter", (100, 380, 0), (560, 450, 88), CUPBOARD, K)
box("Worktop", (96, 376, 88), (560, 450, 92), WOOD, K)
box("Kettle", (300, 400, 92), (330, 430, 118), KETTLE, K, CYLINDER)
box("Table", (180, 120, 72), (380, 260, 76), TABLE, K)
box("Table_Leg", (270, 180, 0), (290, 200, 72), TABLE, K)
box("MayasMug", (250, 395, 92), (259, 404, 103), MUG, K, CYLINDER)  # always: Maya's mug
light(unreal.RectLight, "Morning", (580, 225, 170), (0, 180, 0), K, 25.0, 6000.0)
light(unreal.PointLight, "Kitchen_Ceiling", (300, 225, 240), (0, 0, 0), K, 6.0, 3300.0)
# Two: the second mug, full, by the kettle; Rhea's to pour away
second = interactable("SecondMug", K, (348, 405, 97.5), "Pour it away", hold=2.0, mesh=CYLINDER, scale=(0.09, 0.09, 0.11), mat=MUG,
                      fact="scene.Kitchen0740.PouredAway", prompt=(0, 0, 18))
tea = box("SecondMug_Tea", (344, 401, 102.5), (352, 409, 103.5), TEA, K, CYLINDER)
second.set_editor_property("hide_on_use", [tea])
second.set_editor_property("use_sound", unreal.load_asset("/Game/Audio/sfx_pour"))
# One: nothing there; her hand reaches for the usual place
empty = interactable("EmptyPlace", K, (290, 400, 92), "Reach for your mug", fact="scene.Kitchen0740.ReachedForMug", prompt=(0, 0, 20))
maya = place(spawn_cast(actors, "Mum", "Maya", unreal.Vector(165, 335, 0), unreal.Rotator(yaw=-40.0), IDLE), "Maya", K)  # her Echo: Maya's own MetaHuman, in front of the worktop (at y 410 she stood in it)
rhea = player("Rhea", (480, 80, 92), 120.0)
ambience("amb_kitchen", (300, 225, 150))
d = actors.spawn_actor_from_class(unreal.KitchenDirector, unreal.Vector(300, 225, 200), unreal.Rotator())
place(d, "KitchenDirector", "Logic")
for k, v in {"player": rhea, "second_mug": second, "empty_place": empty,
             "opening_card": unreal.Text("Day 11 · 07:40"), "tracker_button": unreal.Text("Play"),
             "chapter_title": unreal.Text("Chapter 11 · 07:40"), "music": "mus_rhea",
             "next_level": "Ch11",
             "line_two": unreal.Text("Maya made your tea again. Someone deferred her purge."),
             "line_one": unreal.Text("Maya made one mug this morning. Her drift was purged at 08:14 yesterday.")}.items():
    d.set_editor_property(k, v)
unreal.EditorLoadingAndSavingUtils.save_map(world, "/Game/Maps/Kitchen0740")
print("MVP built: Kitchen0740")
