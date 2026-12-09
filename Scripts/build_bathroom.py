"""Build /Game/Maps/Prologue: a small Board-flat bathroom at night (re-runnable; replaces the level's actors).

Room interior: X 0..240 (bath wall .. sink wall), Y 0..200, Z 0..240, in cm.
She sits on the bath's front edge at (80, 70) facing the mirror on the sink wall (+X).
"""
import unreal

MAT_DIR = "/Game/Prologue/Materials"
LEVEL = "/Game/Maps/Prologue"
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")          # 100 cm, pivot at centre
CYLINDER = unreal.load_asset("/Engine/BasicShapes/Cylinder")  # 100 cm, pivot at centre

tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


# ---------- materials ----------
def material(name, build):
    path = f"{MAT_DIR}/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    mat = tools.create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    build(mat)
    mel.recompile_material(mat)
    eal.save_asset(path)
    return mat


def param(mat, cls, name, value, x, y):
    node = mel.create_material_expression(mat, cls, x, y)
    node.set_editor_property("parameter_name", name)
    node.set_editor_property("default_value", value)
    return node


def build_surface(mat):
    base = param(mat, unreal.MaterialExpressionVectorParameter, "Color", unreal.LinearColor(0.8, 0.8, 0.8, 1), -400, 0)
    rough = param(mat, unreal.MaterialExpressionScalarParameter, "Roughness", 0.5, -400, 200)
    metal = param(mat, unreal.MaterialExpressionScalarParameter, "Metallic", 0.0, -400, 300)
    glow = param(mat, unreal.MaterialExpressionVectorParameter, "Emissive", unreal.LinearColor(0, 0, 0, 1), -400, 400)
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(glow, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)


def build_tile(mat):
    # world-space tiles with grout lines; surfaces sit 7 cm off the grid so a wall never lands in a grout band
    wp = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -900, 0)
    size = param(mat, unreal.MaterialExpressionScalarParameter, "TileSize", 15.0, -900, 150)
    grout_w = param(mat, unreal.MaterialExpressionScalarParameter, "GroutWidth", 0.035, -900, 250)
    custom = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, -600, 0)
    custom.set_editor_property("code",
        "float3 f = abs(frac((WP + 7.0) / Size) - 0.5);\n"
        "float e = 0.5 - W;\n"
        "return max(max(step(e, f.x), step(e, f.y)), step(e, f.z));")
    custom.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    inputs = []
    for n in ("WP", "Size", "W"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        inputs.append(ci)
    custom.set_editor_property("inputs", inputs)
    mel.connect_material_expressions(wp, "", custom, "WP")
    mel.connect_material_expressions(size, "", custom, "Size")
    mel.connect_material_expressions(grout_w, "", custom, "W")
    tile = param(mat, unreal.MaterialExpressionVectorParameter, "TileColor", unreal.LinearColor(0.6, 0.66, 0.62, 1), -600, 250)
    grout = param(mat, unreal.MaterialExpressionVectorParameter, "GroutColor", unreal.LinearColor(0.35, 0.34, 0.31, 1), -600, 400)
    color = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -300, 200)
    mel.connect_material_expressions(tile, "", color, "A")
    mel.connect_material_expressions(grout, "", color, "B")
    mel.connect_material_expressions(custom, "", color, "Alpha")
    r_tile = param(mat, unreal.MaterialExpressionScalarParameter, "TileRoughness", 0.22, -600, 550)
    r_grout = param(mat, unreal.MaterialExpressionScalarParameter, "GroutRoughness", 0.85, -600, 650)
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -300, 500)
    mel.connect_material_expressions(r_tile, "", rough, "A")
    mel.connect_material_expressions(r_grout, "", rough, "B")
    mel.connect_material_expressions(custom, "", rough, "Alpha")
    mel.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)


M_SURFACE = material("M_Surface", build_surface)
M_TILE = material("M_Tile", build_tile)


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


WALL = instance("MI_WallTile", M_TILE, {"TileColor": (0.42, 0.52, 0.47, 1)})
FLOOR = instance("MI_FloorTile", M_TILE, {"TileColor": (0.33, 0.30, 0.26, 1), "GroutColor": (0.16, 0.15, 0.13, 1)},
                 {"TileSize": 30.0, "TileRoughness": 0.45})
CEILING = instance("MI_Ceiling", M_SURFACE, {"Color": (0.62, 0.62, 0.6, 1)}, {"Roughness": 0.9})
ENAMEL = instance("MI_Enamel", M_SURFACE, {"Color": (0.78, 0.78, 0.76, 1)}, {"Roughness": 0.12})
CHROME = instance("MI_Chrome", M_SURFACE, {"Color": (0.9, 0.9, 0.9, 1)}, {"Roughness": 0.08, "Metallic": 1.0})
MIRROR = instance("MI_Mirror", M_SURFACE, {"Color": (0.95, 0.95, 0.95, 1)}, {"Roughness": 0.0, "Metallic": 1.0})
DOOR = instance("MI_Door", M_SURFACE, {"Color": (0.45, 0.36, 0.27, 1)}, {"Roughness": 0.6})
WINDOW = instance("MI_NightWindow", M_SURFACE, {"Color": (0.02, 0.02, 0.03, 1), "Emissive": (0.01, 0.018, 0.04, 1)}, {"Roughness": 0.3})
TOWEL = instance("MI_Towel", M_SURFACE, {"Color": (0.45, 0.2, 0.18, 1)}, {"Roughness": 1.0})
PHONE = instance("MI_PhoneBody", M_SURFACE, {"Color": (0.02, 0.02, 0.02, 1)}, {"Roughness": 0.3})
PHONE_SCREEN = instance("MI_PhoneScreen", M_SURFACE, {"Color": (0, 0, 0, 1), "Emissive": (1.2, 1.25, 1.35, 1)}, {"Roughness": 0.1})


# ---------- level ----------
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if eal.does_asset_exist(LEVEL):
    levels.load_level(LEVEL)
else:
    levels.new_level(LEVEL)
for a in actors.get_all_level_actors():
    actors.destroy_actor(a)


def box(label, lo, hi, mat, mesh=CUBE, rot=(0, 0, 0)):
    """Axis-aligned box between corners lo and hi (cm)."""
    lo, hi = unreal.Vector(*lo), unreal.Vector(*hi)
    centre = (lo + hi) * 0.5
    a = actors.spawn_actor_from_object(mesh, centre, unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    a.set_actor_label(label)
    a.set_actor_scale3d((hi - lo) * 0.01)
    a.static_mesh_component.set_material(0, mat)
    a.set_folder_path("Bathroom")
    return a


T = 10  # wall thickness
box("Floor", (-T, -T, -T), (240 + T, 200 + T, 0), FLOOR)
box("Ceiling", (-T, -T, 240), (240 + T, 200 + T, 240 + T), CEILING)
box("Wall_Bath", (-T, 0, 0), (0, 200, 240), WALL)
box("Wall_Sink", (240, 0, 0), (240 + T, 200, 240), WALL)
box("Wall_Side", (0, -T, 0), (240, 0, 240), WALL)
box("Wall_Door_A", (0, 200, 0), (150, 200 + T, 240), WALL)
box("Wall_Door_B", (225, 200, 0), (240, 200 + T, 240), WALL)
box("Wall_Door_Top", (150, 200, 205), (225, 200 + T, 240), WALL)
box("Door", (150, 203, 0), (225, 207, 205), DOOR)
box("DoorHandle", (212, 199, 98), (220, 203, 102), CHROME)
box("Window", (-2, 30, 160), (0, 110, 210), WINDOW)

# bath along the bath wall: outer 75 x 170, rim 45 high, 5 cm walls
box("Bath_Base", (0, 0, 0), (75, 170, 8), ENAMEL)
box("Bath_Back", (0, 0, 0), (6, 170, 45), ENAMEL)
box("Bath_Front", (69, 0, 0), (75, 170, 45), ENAMEL)
box("Bath_End_A", (0, 0, 0), (75, 6, 45), ENAMEL)
box("Bath_End_B", (0, 164, 0), (75, 170, 45), ENAMEL)
box("Bath_Panel", (75, 0, 0), (77, 170, 42), ENAMEL)
box("Bath_Tap", (30, 6, 42), (40, 16, 50), CHROME)

# sink and mirror on the sink wall; the mirror sits low enough to show a seated face
box("Sink_Pedestal", (205, 60, 0), (225, 80, 72), ENAMEL, CYLINDER)
box("Sink_Basin", (195, 45, 72), (240, 95, 86), ENAMEL)
box("Sink_Tap", (232, 66, 86), (238, 74, 96), CHROME)
box("Mirror_Frame", (237, 38, 98), (240, 102, 172), CHROME)
mirror = box("Mirror", (236.5, 40, 100), (237, 100, 170), MIRROR)
box("TowelRail", (150, 196, 120), (200, 199, 122), CHROME)
box("Towel", (155, 193, 80), (190, 196, 121), TOWEL)

# the phone, roughly where her hands will be (re-placed once she is posed)
phone = box("Phone", (100, 66.5, 104), (100.8, 73.5, 119), PHONE, rot=(0, 0, 0))
phone.set_folder_path("Mum")

# ---------- lights ----------
def spawn(cls, label, loc, rot=(0, 0, 0), folder="Lighting"):
    a = actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


# fluorescent strip over the mirror, slightly green and cold
strip = spawn(unreal.RectLight, "MirrorStrip", (225, 70, 180), (0, -90, 0))
c = strip.rect_light_component
c.set_editor_property("source_width", 55.0)
c.set_editor_property("source_height", 6.0)
c.set_editor_property("intensity", 9.0)
c.set_editor_property("use_temperature", True)
c.set_editor_property("temperature", 4600.0)
c.set_editor_property("light_color", unreal.Color(235, 255, 238))
c.set_editor_property("barn_door_angle", 70.0)
box("MirrorStrip_Fitting", (226, 40, 178), (236, 100, 184), CEILING).set_folder_path("Lighting")

# the phone screen on her face
phone_light = spawn(unreal.RectLight, "PhoneLight", (101, 70, 108), (31, 180, 0), "Mum")
c = phone_light.rect_light_component
c.set_editor_property("source_width", 7.0)
c.set_editor_property("source_height", 15.0)
c.set_editor_property("intensity", 1.5)
c.set_editor_property("attenuation_radius", 120.0)
c.set_editor_property("use_temperature", True)
c.set_editor_property("temperature", 7500.0)

# a little city light through the window
night = spawn(unreal.RectLight, "WindowNight", (2, 70, 185), (0, 0, 0))
c = night.rect_light_component
c.set_editor_property("source_width", 80.0)
c.set_editor_property("source_height", 50.0)
c.set_editor_property("intensity", 0.6)
c.set_editor_property("light_color", unreal.Color(120, 150, 255))

# ---------- mirror reflection, camera, post ----------
planar = spawn(unreal.PlanarReflection, "MirrorReflection", (236.4, 70, 135), (90, 0, 0))
planar.set_actor_scale3d(unreal.Vector(0.35, 0.35, 1))
pc = planar.get_component_by_class(unreal.PlanarReflectionComponent)
pc.set_editor_property("normal_distortion_strength", 0.0)
pc.set_editor_property("distance_from_plane_fadeout_start", 8.0)
pc.set_editor_property("distance_from_plane_fadeout_end", 12.0)
pc.set_editor_property("screen_percentage", 100)

cam = spawn(unreal.CineCameraActor, "ShotCamera", (32, 108, 142), (-2, -10.5, 0), "Camera")
cc = cam.get_cine_camera_component()
fb = cc.get_editor_property("filmback")
fb.set_editor_property("sensor_width", 36.0)
fb.set_editor_property("sensor_height", 20.25)
cc.set_editor_property("filmback", fb)
cc.set_editor_property("current_focal_length", 30.0)
cc.set_editor_property("current_aperture", 2.0)
fs = cc.get_editor_property("focus_settings")
fs.set_editor_property("manual_focus_distance", 360.0)  # camera -> mirror -> her face
cc.set_editor_property("focus_settings", fs)

glass = spawn(unreal.SceneCapture2D, "GlassCapture", (101, 70, 108), (31, 180, 0), "Mum")
glass.capture_component2d.set_editor_property("fov_angle", 70.0)

ppv = spawn(unreal.PostProcessVolume, "Post", (120, 100, 120), folder="Camera")
ppv.set_editor_property("unbound", True)
s = ppv.settings
for k, v in {
    "override_auto_exposure_method": True, "auto_exposure_method": unreal.AutoExposureMethod.AEM_MANUAL,
    "override_auto_exposure_bias": True, "auto_exposure_bias": 9.0,
    "override_vignette_intensity": True, "vignette_intensity": 0.55,
    "override_film_grain_intensity": True, "film_grain_intensity": 0.25,
    "override_bloom_intensity": True, "bloom_intensity": 0.4,
    "override_scene_fringe_intensity": True, "scene_fringe_intensity": 0.3,
    "override_white_temp": True, "white_temp": 5600.0,
}.items():
    s.set_editor_property(k, v)
ppv.set_editor_property("settings", s)

levels.save_current_level()
print("bathroom built:", len(actors.get_all_level_actors()), "actors")
