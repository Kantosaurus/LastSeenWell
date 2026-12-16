"""Add the playable evening to /Game/Maps/Prologue (greybox; re-runnable: removes what it built before).

Specs: design/gdd/exploration-and-interaction.md, small-hands-interactions.md, ambient-npc-behaviour.md,
chapter-and-scene-flow.md. The bathroom (Scripts/build_bathroom.py) is X 0..240, Y 0..200; the flat is
built on its door side (Y 210..610), the street far away (Y around -2000), joined by a curtain cut.
"""
import unreal
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chapter_kit import spawn_cast  # noqa: E402

LEVEL = "/Game/Maps/Prologue"
MAT_DIR = "/Game/Prologue/Materials"
FOLDERS = ("Evening", "Evening/Street", "Evening/Flat", "Evening/Bath", "Evening/Logic")
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
CYLINDER = unreal.load_asset("/Engine/BasicShapes/Cylinder")
SPHERE = unreal.load_asset("/Engine/BasicShapes/Sphere")

tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# ---------- locomotion: Mum's MetaHuman skeleton plays the UE5 mannequin's idle/walk ----------
mh_skel = unreal.load_asset("/Game/MetaHumans/Mum/Body/SKM_Mum_BodyMesh").skeleton
manny_skel = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin")
if manny_skel not in list(mh_skel.get_editor_property("compatible_skeletons") or []):
    mh_skel.add_compatible_skeleton(manny_skel)
    eal.save_loaded_asset(mh_skel)
LOCOMOTION = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run")
try:
    for p in LOCOMOTION.get_editor_property("blend_parameters"):
        print("EVENING blend axis", p.get_editor_property("display_name"), p.get_editor_property("min"), p.get_editor_property("max"))
except Exception as e:
    print("EVENING blend axis unreadable:", e)
IDLE = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")


# ---------- materials (same master as the bathroom) ----------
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
    eal.save_asset(path, only_if_is_dirty=False)   # parameter edits from Python leave the package clean
    return mi


ASPHALT = instance("MI_Asphalt", M_SURFACE, {"Color": (0.035, 0.035, 0.04, 1)}, {"Roughness": 0.55})
PAVING = instance("MI_Paving", M_TILE, {"TileColor": (0.16, 0.16, 0.15, 1), "GroutColor": (0.08, 0.08, 0.08, 1)}, {"TileSize": 60.0, "TileRoughness": 0.7})
BRICK = instance("MI_BlockWall", M_SURFACE, {"Color": (0.12, 0.09, 0.08, 1)}, {"Roughness": 0.9})
METAL = instance("MI_DarkMetal", M_SURFACE, {"Color": (0.05, 0.05, 0.05, 1)}, {"Roughness": 0.4, "Metallic": 1.0})
GLASS = instance("MI_ShelterGlass", M_SURFACE, {"Color": (0.015, 0.018, 0.02, 1)}, {"Roughness": 0.35, "Metallic": 0.0})
BUS = instance("MI_Bus", M_SURFACE, {"Color": (0.05, 0.16, 0.1, 1)}, {"Roughness": 0.35})
BUS_WINDOWS = instance("MI_BusWindows", M_SURFACE, {"Color": (0.02, 0.02, 0.02, 1), "Emissive": (1.6, 1.5, 1.1, 1)}, {"Roughness": 0.2})
LAMP_GLOW = instance("MI_SodiumGlow", M_SURFACE, {"Color": (0, 0, 0, 1), "Emissive": (12, 6, 1.5, 1)}, {"Roughness": 0.5})
BAG = instance("MI_PaperBag", M_SURFACE, {"Color": (0.45, 0.33, 0.2, 1)}, {"Roughness": 0.95})
FLOOR = instance("MI_FlatFloor", M_TILE, {"TileColor": (0.30, 0.22, 0.15, 1), "GroutColor": (0.22, 0.16, 0.11, 1)}, {"TileSize": 90.0, "TileRoughness": 0.6})
PAINT = instance("MI_FlatWall", M_SURFACE, {"Color": (0.55, 0.52, 0.45, 1)}, {"Roughness": 0.9})
CEILING = unreal.load_asset(f"{MAT_DIR}/MI_Ceiling")
WOOD = instance("MI_Worktop", M_SURFACE, {"Color": (0.35, 0.25, 0.16, 1)}, {"Roughness": 0.5})
CUPBOARD = instance("MI_Cupboard", M_SURFACE, {"Color": (0.62, 0.62, 0.58, 1)}, {"Roughness": 0.6})
SOFA = instance("MI_Sofa", M_SURFACE, {"Color": (0.2, 0.24, 0.3, 1)}, {"Roughness": 1.0})
KETTLE = instance("MI_Kettle", M_SURFACE, {"Color": (0.75, 0.75, 0.73, 1)}, {"Roughness": 0.2, "Metallic": 1.0})
KETTLE_ON = instance("MI_KettleOn", M_SURFACE, {"Color": (0, 0, 0, 1), "Emissive": (8, 0.6, 0.2, 1)})
MUG = instance("MI_Mug", M_SURFACE, {"Color": (0.85, 0.83, 0.78, 1)}, {"Roughness": 0.3})
TEA = instance("MI_Tea", M_SURFACE, {"Color": (0.18, 0.09, 0.04, 1)}, {"Roughness": 0.1})
BOWL = instance("MI_Bowl", M_SURFACE, {"Color": (0.6, 0.6, 0.62, 1)}, {"Roughness": 0.25, "Metallic": 1.0})
CAT_FOOD = instance("MI_CatFood", M_SURFACE, {"Color": (0.3, 0.17, 0.1, 1)}, {"Roughness": 0.7})
CAT_FUR = instance("MI_CatFur", M_SURFACE, {"Color": (0.12, 0.1, 0.09, 1)}, {"Roughness": 1.0})
WATER = instance("MI_BathWater", M_SURFACE, {"Color": (0.35, 0.42, 0.42, 1)}, {"Roughness": 0.03})
DOOR = unreal.load_asset(f"{MAT_DIR}/MI_Door")
CHROME = unreal.load_asset(f"{MAT_DIR}/MI_Chrome")

# ---------- level: clear what this script built before ----------
world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
for a in actors.get_all_level_actors():
    if str(a.get_folder_path()).startswith("Evening"):
        actors.destroy_actor(a)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}


def place(a, label, folder):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def box(label, lo, hi, mat, folder, mesh=CUBE, movable=False):
    lo, hi = unreal.Vector(*lo), unreal.Vector(*hi)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, (lo + hi) * 0.5, unreal.Rotator())
    a.static_mesh_component.set_static_mesh(mesh)
    a.set_actor_scale3d((hi - lo) * 0.01)
    a.static_mesh_component.set_material(0, mat)
    if movable:
        a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    return place(a, label, folder)


KIT = "/Game/ModernKitchenClutterPack/Mesh/GameReady"


def fitted(path, x, y, base_z, size):
    """A kitchen-pack model: its uniform scale so its largest side is `size` cm, and the point that stands it on base_z
    centred on x, y. Returns (mesh, location, scale)."""
    m = unreal.load_asset(path)
    bb = m.get_bounding_box()
    s = size / max(bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z, 1e-3)
    return m, (x - (bb.min.x + bb.max.x) / 2 * s, y - (bb.min.y + bb.max.y) / 2 * s, base_z - bb.min.z * s), (s, s, s)


def prop(label, path, x, y, base_z, size, folder, yaw=0.0):
    m, loc, sc = fitted(path, x, y, base_z, size)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(yaw=yaw))
    a.static_mesh_component.set_static_mesh(m)
    a.set_actor_scale3d(unreal.Vector(*sc))
    return place(a, label, folder)


def light(cls, label, loc, rot, folder, intensity, kelvin, radius=None):
    a = actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    c = a.get_component_by_class(unreal.LightComponent)
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", kelvin)
    if radius:
        c.set_editor_property("attenuation_radius", radius)
    return place(a, label, folder)


def interactable(label, folder, loc, verb, hold=0.0, mesh=None, scale=(1, 1, 1), mat=None, fact="",
                 prompt=(0, 0, 20), enabled=True, radius=0.0):
    a = actors.spawn_actor_from_class(unreal.Interactable, unreal.Vector(*loc), unreal.Rotator())
    m = a.get_component_by_class(unreal.StaticMeshComponent)
    if mesh:
        m.set_static_mesh(mesh)
        a.set_actor_scale3d(unreal.Vector(*scale))
        if mat:
            m.set_material(0, mat)
    a.set_editor_property("verb", unreal.Text(verb))
    a.set_editor_property("hold_time", hold)
    a.set_editor_property("enabled", enabled)
    a.set_editor_property("fact", fact)
    a.set_editor_property("prompt_offset", unreal.Vector(*prompt))
    a.set_editor_property("use_radius_override", radius)
    return place(a, label, folder)


def point(label, loc, yaw=0.0):
    a = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*loc), unreal.Rotator(yaw=yaw))
    return place(a, label, "Evening/Logic")


# ---------- the street (night, after her A&E shift) ----------
S = "Evening/Street"
box("Road", (-3200, -2450, -22), (-800, -2050, -12), ASPHALT, S)
box("Kerb", (-3200, -2052, -12), (-800, -2040, 0), PAVING, S)
box("Pavement", (-3200, -2040, -10), (-800, -1690, 0), PAVING, S)
box("Frontage", (-3200, -1690, 0), (-800, -1670, 650), BRICK, S)
box("Frontage_Far", (-3200, -2850, -22), (-800, -2830, 650), BRICK, S)
for x in (-2900, -2050, -1250):
    box(f"LampPost_{x}", (x - 6, -2030, 0), (x + 6, -2018, 520), METAL, S, CYLINDER)
    box(f"LampHead_{x}", (x - 25, -2060, 505), (x + 25, -2000, 515), LAMP_GLOW, S)
    light(unreal.SpotLight, f"Sodium_{x}", (x, -2030, 500), (-90, 0, 0), S, 900.0, 2100.0, 1400.0)
# the bus shelter where she got off
box("Shelter_Back", (-2560, -1745, 0), (-2300, -1740, 230), GLASS, S)
box("Shelter_Side", (-2560, -1900, 0), (-2555, -1745, 230), GLASS, S)
box("Shelter_Roof", (-2570, -1910, 230), (-2290, -1735, 240), METAL, S)
box("Shelter_Bench", (-2540, -1790, 40), (-2320, -1755, 46), METAL, S)
bus = box("Bus", (-2700, -2400, -12), (-1600, -2150, 290), BUS, S, movable=True)
bus_windows = box("Bus_Windows", (-2690, -2152, 150), (-1610, -2148, 250), BUS_WINDOWS, S, movable=True)
bus_windows.attach_to_actor(bus, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
moon = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(-2000, -2000, 2000), unreal.Rotator(pitch=-35, yaw=40))
moon.get_component_by_class(unreal.LightComponent).set_editor_property("intensity", 0.15)
moon.get_component_by_class(unreal.LightComponent).set_editor_property("light_color", unreal.Color(170, 190, 255))
place(moon, "Moonlight", S)

# the man by the wall, past the shelter: Walter's MetaHuman, standing idle
man = spawn_cast(actors, "Walter", "HomelessMan", unreal.Vector(-2100, -1720, 0), unreal.Rotator(yaw=180), IDLE)
place(man, "HomelessMan", S)
food_bag = box("FoodBag", (-2140, -1790, 0), (-2116, -1774, 28), BAG, S, movable=True)
give = interactable("GiveFood", S, (-2100, -1740, 0), "Give food", hold=1.0, fact="scene.Prologue.FoodGiven", prompt=(0, 0, 110), radius=140.0)
give.set_editor_property("show_on_use", [food_bag])
street_exit = point("StreetExit", (-1150, -1880, 0))
player_start = (-2440, -1990, 92)

# ---------- the flat (hall and kitchen open plan, the bathroom door on its south wall) ----------
F = "Evening/Flat"
box("Flat_Floor", (-10, 210, -10), (610, 620, 0), FLOOR, F)
box("Flat_Ceiling", (-10, 210, 240), (610, 620, 250), CEILING, F)
box("Flat_Wall_W", (-10, 210, 0), (0, 610, 240), PAINT, F)
box("Flat_Wall_N", (-10, 610, 0), (610, 620, 240), PAINT, F)
box("Flat_Wall_E", (600, 210, 0), (610, 610, 240), PAINT, F)
box("Flat_Wall_S", (240, 200, 0), (610, 210, 240), PAINT, F)
box("FrontDoor", (596, 255, 0), (600, 345, 205), DOOR, F)
# kitchen run: kick plate, carcass, door gaps and bar handles, worktop with a lip, wall cupboards, splashback
SHADOW = instance("MI_Gap", M_SURFACE, {"Color": (0.03, 0.03, 0.03, 1)}, {"Roughness": 0.9})
STEEL = instance("MI_Handle", M_SURFACE, {"Color": (0.6, 0.6, 0.6, 1)}, {"Roughness": 0.3, "Metallic": 1.0})
SPLASH = instance("MI_Splashback", M_TILE, {"TileColor": (0.72, 0.72, 0.68, 1), "GroutColor": (0.5, 0.5, 0.47, 1)}, {"TileSize": 15.0, "TileRoughness": 0.2})
box("Counter_Kick", (184, 556, 0), (540, 610, 10), SHADOW, F)
box("Counter", (180, 550, 10), (540, 610, 86), CUPBOARD, F)
for i, x in enumerate(range(180, 540, 60)):
    box(f"Counter_Gap{i}", (x - 0.4, 549.6, 12), (x + 0.4, 550.2, 84), SHADOW, F)
    box(f"Counter_Handle{i}", (x + 40, 548, 76), (x + 54, 549.6, 77.5), STEEL, F)
box("Counter_DrawerLine", (180, 549.6, 70), (540, 550.2, 70.8), SHADOW, F)
box("Worktop", (176, 546, 86), (540, 610, 90), WOOD, F)
box("Splashback", (180, 606, 90), (540, 610, 150), SPLASH, F)
box("WallCupboards", (190, 575, 150), (530, 610, 215), CUPBOARD, F)
for i, x in enumerate(range(190, 530, 68)):
    box(f"WallCupboard_Gap{i}", (x - 0.4, 574.6, 152), (x + 0.4, 575.2, 213), SHADOW, F)
    box(f"WallCupboard_Handle{i}", (x + 56, 573, 152), (x + 57.5, 574.6, 166), STEEL, F)
box("WallCupboards_Under", (190, 575, 149), (530, 610, 150), SHADOW, F)
# clutter on the worktop (kept clear of the kettle at x 300 and the mug at x 360)
prop("Pot", f"{KIT}/KitchenClutter_Pot_01", 220, 585, 90, 26, F)
prop("UtensilRack", f"{KIT}/UtensilsFixed_Rack", 450, 600, 90, 30, F)
prop("Plates", f"{KIT}/KitchenClutter_Plate_Dinner", 500, 585, 90, 26, F)
prop("Plates2", f"{KIT}/KitchenClutter_Plate_Dinner_001", 500, 585, 91.2, 25, F)
prop("TeaCup", f"{KIT}/KitchenClutter_Teacup", 410, 575, 90, 11, F, yaw=40)
# sofa: base, two seat cushions, back cushions, arms
box("Sofa_Base", (6, 380, 8), (96, 560, 30), SOFA, F)
box("Sofa_Feet", (12, 386, 0), (90, 554, 8), SHADOW, F)
box("Sofa_Seat1", (22, 392, 30), (94, 469, 44), SOFA, F)
box("Sofa_Seat2", (22, 471, 30), (94, 548, 44), SOFA, F)
box("Sofa_Back", (0, 380, 8), (22, 560, 85), SOFA, F)
box("Sofa_ArmS", (6, 380, 30), (96, 392, 62), SOFA, F)
box("Sofa_ArmN", (6, 548, 30), (96, 560, 62), SOFA, F)
CUSHION = instance("MI_Cushion", M_SURFACE, {"Color": (0.55, 0.32, 0.2, 1)}, {"Roughness": 1.0})
cushion = box("Sofa_Cushion", (22, 500, 44), (34, 540, 80), CUSHION, F)
cushion.set_actor_rotation(unreal.Rotator(pitch=0, yaw=0, roll=-8), False)
box("CatBed", (130, 420, 0), (180, 470, 8), SOFA, F)
box("CatBed_Rim", (128, 418, 0), (182, 422, 12), SOFA, F)
kettle_light = box("KettleLight", (296, 566, 90), (300, 570, 94), KETTLE_ON, F, SPHERE)
kettle_light.set_actor_hidden_in_game(True)
tea = box("Tea", (356, 572, 90.5), (364, 580, 90.6), TEA, F, CYLINDER, movable=True)
tea.set_actor_hidden_in_game(True)
cat_food = box("CatFood", (462, 492, 1), (478, 508, 4), CAT_FOOD, F, CYLINDER)
cat_food.set_actor_hidden_in_game(True)
mug_mesh, mug_at, mug_scale = fitted(f"{KIT}/KitchenClutter_Mug", 360, 576, 90, 11)
mug = interactable("Mug", F, mug_at, "Pour the tea", hold=2.0, mesh=mug_mesh, scale=mug_scale,
                   fact="scene.Prologue.TeaMade", enabled=False, prompt=(0, 0, 18))
mug.set_editor_property("show_on_use", [tea])
mug.set_editor_property("effect_target", tea)
mug.set_editor_property("used_offset", unreal.Vector(0, 0, 4))
mug.set_editor_property("used_scale", unreal.Vector(0.065, 0.065, 0.08))  # inside the mug's rim
mug.set_editor_property("effect_time", 2.0)
kettle_mesh, kettle_at, kettle_scale = fitted(f"{KIT}/Teapot_Full", 300, 578, 90, 24)
kettle = interactable("Kettle", F, kettle_at, "Put the kettle on", mesh=kettle_mesh, scale=kettle_scale,
                      fact="scene.Prologue.KettleOn", prompt=(0, 0, 32))
kettle.set_editor_property("show_on_use", [kettle_light])
kettle.set_editor_property("enable_on_use", [mug])
kettle.set_editor_property("enable_delay", 15.0)  # small-hands: KettleBoilTime 15 s
bowl_mesh, bowl_at, bowl_scale = fitted(f"{KIT}/KitchenClutter_Bowl_Small", 470, 500, 0, 16)
bowl = interactable("CatBowl", F, bowl_at, "Feed the cat", mesh=bowl_mesh, scale=bowl_scale,
                    fact="scene.Prologue.PetFed", prompt=(0, 0, 40))
bowl.set_editor_property("show_on_use", [cat_food])
cat = actors.spawn_actor_from_class(unreal.AmbientCat, unreal.Vector(155, 445, 8), unreal.Rotator(yaw=-30))
for c in cat.get_components_by_class(unreal.StaticMeshComponent):
    c.set_material(0, CAT_FUR)
cat.set_editor_property("bowl_spot", unreal.Vector(470, 455, 0))
place(cat, "Cat", F)
light(unreal.PointLight, "KitchenLight", (360, 470, 225), (0, 0, 0), F, 18.0, 3000.0, 700.0)
light(unreal.PointLight, "HallLamp", (540, 300, 200), (0, 0, 0), F, 6.0, 2700.0, 450.0)
flat_start = point("FlatStart", (540, 300, 92), 180.0)

# ---------- the bathroom: door open while she walks, taps, the water, her seat ----------
B = "Evening/Bath"
door = by_label["Door"]
door.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
door_closed = unreal.Transform(unreal.Vector(187.5, 205, 102.5), unreal.Rotator(), unreal.Vector(0.75, 0.04, 2.05))
door.set_actor_transform(door_closed, False, True)
door.set_actor_location_and_rotation(unreal.Vector(223, 247.5, 102.5), unreal.Rotator(yaw=90), False, True)  # swung open into the hall
by_label["DoorHandle"].set_actor_hidden_in_game(True)
# nothing she brushes past in the doorway should stop her (hidden actors still collide)
for n in ("DoorHandle", "Towel", "TowelRail"):
    if n in by_label:
        by_label[n].static_mesh_component.set_collision_profile_name("NoCollision")
water = box("BathWater", (6, 6, 6), (69, 164, 8), WATER, B, movable=True)
water.set_actor_hidden_in_game(True)
sit = interactable("SitOnBathEdge", B, (88, 70, 45), "Sit down", fact="scene.Prologue.SatOnBathEdge", prompt=(0, 0, 0), enabled=False)
taps = interactable("BathTaps", B, (35, 11, 46), "Run the bath", mesh=CUBE, scale=(0.1, 0.1, 0.08), mat=CHROME,
                    fact="scene.Prologue.BathRun", prompt=(0, 0, 25), radius=130.0)
taps.set_editor_property("show_on_use", [water])
taps.set_editor_property("effect_target", water)
taps.set_editor_property("used_offset", unreal.Vector(0, 0, 26))
taps.set_editor_property("effect_time", 8.0)
taps.set_editor_property("enable_on_use", [sit])
taps.set_editor_property("enable_delay", 4.0)
taps.set_editor_property("use_sound", unreal.load_asset("/Game/Audio/sfx_bath_fill"))
kettle.set_editor_property("use_sound", unreal.load_asset("/Game/Audio/sfx_kettle"))
mug.set_editor_property("use_sound", unreal.load_asset("/Game/Audio/sfx_pour"))
give.set_editor_property("use_sound", unreal.load_asset("/Game/Audio/sfx_give_bag"))  # audio.md: a bag passing hand to hand
bowl.set_editor_property("use_sound", unreal.load_asset("/Game/Audio/sfx_feed"))      # audio.md: dry food into a bowl
if "Bath_Tap" in by_label:
    by_label["Bath_Tap"].set_actor_hidden_in_game(True)

# the mirror follows whichever camera is looking (reflections-and-black-glass.md decision 1)
mirror_cap = by_label["MirrorCapture"]
mirror_cap.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
follower = actors.spawn_actor_from_class(unreal.MirrorFollower, unreal.Vector(236, 70, 135), unreal.Rotator())
follower.set_editor_property("capture", mirror_cap)
follower.set_editor_property("glass", by_label["Mirror"])
follower.set_editor_property("plane_point", unreal.Vector(236.5, 70, 135))
follower.set_editor_property("plane_normal", unreal.Vector(-1, 0, 0))
place(follower, "MirrorFollower", B)

# ---------- her, and the directors ----------
L = "Evening/Logic"
mum_class = unreal.EditorAssetLibrary.load_blueprint_class("/Game/MetaHumans/Mum/BP_Mum")
walker = actors.spawn_actor_from_class(unreal.EveningCharacter, unreal.Vector(*player_start), unreal.Rotator(yaw=0))
walker.set_editor_property("meta_human_class", mum_class)
walker.set_editor_property("locomotion", LOCOMOTION)
walker.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.PLAYER0)
place(walker, "Her", L)
cat.set_editor_property("watch", walker)

stroke = by_label["PrologueDirector"]
stroke.set_editor_property("start_on_begin_play", False)
stroke.set_editor_property("next_level", "Ch01")  # running order: the prologue, then Chapter 1

director = actors.spawn_actor_from_class(unreal.EveningDirector, unreal.Vector(0, 0, 300), unreal.Rotator())
place(director, "EveningDirector", L)
for k, v in {
    "player": walker, "stroke": stroke, "street_exit": street_exit, "flat_start": flat_start, "sit": sit,
    "cat_bowl": bowl, "cat": cat, "bus": bus, "bathroom_door": door, "door_closed": door_closed,
    "hidden_until_stroke": [by_label[n] for n in ("Mum", "Phone", "PhoneLight", "Towel", "TowelRail") if n in by_label],  # the towel hangs on the door, back when it closes
    "hidden_at_stroke": [cat],
}.items():
    director.set_editor_property(k, v)


def ambience(label, loc, name, auto=True):
    a = actors.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(*loc), unreal.Rotator())
    ac = a.get_component_by_class(unreal.AudioComponent)
    ac.set_sound(unreal.load_asset(f"/Game/Audio/{name}"))
    ac.set_editor_property("volume_multiplier", 0.7)
    ac.set_editor_property("auto_activate", auto)
    return place(a, label, L)


director.set_editor_property("street_sound", ambience("StreetSound", (-2000, -1900, 150), "amb_street_night"))
director.set_editor_property("flat_sound", ambience("FlatSound", (300, 400, 150), "amb_kitchen", auto=False))


def step(target, shot="", use=True, stop=70.0, wait=1.5, via=()):
    s = unreal.EveningAutoStep()
    s.set_editor_property("target", target)
    s.set_editor_property("via", [unreal.Vector(*p) for p in via])
    s.set_editor_property("use", use)
    s.set_editor_property("stop_distance", stop)
    s.set_editor_property("wait_after", wait)
    s.set_editor_property("shot", shot)
    return s


director.set_editor_property("auto_steps", [
    step(give, "e01_man", stop=95, wait=3.0, via=[(-2300, -1900, 0)]),
    step(street_exit, use=False, stop=30, wait=4.0),
    step(kettle, "e02_kettle", stop=75, via=[(420, 420, 0)]),
    step(bowl, "e03_feed", stop=75, wait=12.0),          # the kettle boils (15 s) while the cat eats
    step(mug, "e04_pour", stop=75, wait=2.0),
    step(by_label["Mirror"], "e05m_mirror", use=False, stop=120, wait=0.5, via=[(300, 320, 0), (187, 270, 0), (187, 150, 0)]),
    step(taps, "e05_bath", stop=80, wait=5.0, via=[(110, 70, 0)]),
    step(sit, "e06_sit", stop=45, wait=0.0),
])

unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
print("EVENING built: street, flat, bath interactions, Her, EveningDirector;", len(director.get_editor_property("auto_steps")), "autoplay steps")
