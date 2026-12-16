"""Open up the Prologue street (re-runnable: replaces the Street folder; run after dress_handbuilt.py).

The bus stop sat on a 24 m strip between two 6.5 m brick walls under a black sky. This makes it a dual
carriageway through the estate: her HDB block with a lit void deck behind the pavement, a planted median, the far
pavement and a park, blocks and an MRT viaduct beyond, a night sky with a moon, LED lamps, traffic both ways, an MRT
train, a drone, people waiting and walking. The player stays on the near pavement (invisible walls).
    Scripts/ue.sh py Scripts/patch_prologue_street.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal  # noqa: E402
from chapter_kit import cast_class, spawn_cast  # noqa: E402
import streetlife  # noqa: E402
from streetlife import BEAM, STREET  # noqa: E402  (headlamp beams light only the street)

LEVEL = "/Game/Maps/Prologue"
MAT_DIR = "/Game/Prologue/Materials"
F = "Street"
X0, X1 = -14000, 9000                    # how far the road runs each way
rng = random.Random(214)

tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder")
SPHERE = unreal.load_asset("/Engine/BasicShapes/Sphere")
M_SURFACE = unreal.load_asset(f"{MAT_DIR}/M_Surface")
M_TILE = unreal.load_asset(f"{MAT_DIR}/M_Tile")
IDLE = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")


def say(*a):
    print("STREET", *a)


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


def surf(name, color, rough=0.8, metal=0.0, glow=None):
    v = {"Color": (*color, 1)}
    if glow:
        v["Emissive"] = (*glow, 1)
    return instance(name, M_SURFACE, v, {"Roughness": rough, "Metallic": metal})


ASPHALT = unreal.load_asset(f"{MAT_DIR}/MI_Asphalt")
PAVING = unreal.load_asset(f"{MAT_DIR}/MI_Paving")
CONCRETE = surf("MI_StreetConcrete", (0.2, 0.2, 0.19), 0.85)
VERGE = surf("MI_Verge", (0.018, 0.032, 0.014), 1.0)
LANE = surf("MI_LaneWhite", (0.55, 0.55, 0.52), 0.6)
YELLOW = surf("MI_KerbYellow", (0.5, 0.36, 0.03), 0.6)
HDB = surf("MI_HDBWall", (0.46, 0.43, 0.38), 0.9)
ACCENT = surf("MI_HDBAccent", (0.07, 0.24, 0.26), 0.7)
DECK = instance("MI_VoidDeckFloor", M_TILE, {"TileColor": (0.25, 0.24, 0.22, 1), "GroutColor": (0.12, 0.12, 0.11, 1)}, {"TileSize": 50.0, "TileRoughness": 0.5})
TUBE = surf("MI_TubeGlow", (0, 0, 0), 0.5, glow=(7, 7.6, 8.4))
WARM = surf("MI_WindowWarm", (0, 0, 0), 0.4, glow=(3.2, 2.2, 1.2))
COOL = surf("MI_WindowCool", (0, 0, 0), 0.4, glow=(1.5, 1.9, 2.6))
DARKWIN = surf("MI_WindowDark", (0.01, 0.012, 0.015), 0.15)
STEEL = surf("MI_LampSteel", (0.2, 0.21, 0.22), 0.35, 1.0)
LED = surf("MI_LEDGlow", (0, 0, 0), 0.5, glow=(26, 23, 18))
HEAD = surf("MI_HeadGlow", (0, 0, 0), 0.3, glow=(40, 39, 36))
TAIL = surf("MI_TailGlow", (0, 0, 0), 0.3, glow=(30, 0.6, 0.4))
TRAIN = surf("MI_TrainBody", (0.6, 0.62, 0.64), 0.3, 1.0)
TRAINWIN = surf("MI_TrainWindows", (0.02, 0.02, 0.02), 0.2, glow=(2.4, 2.6, 2.9))
MOON = surf("MI_MoonGlow", (0, 0, 0), 1.0, glow=(9, 9.3, 10))
NAV_R = surf("MI_NavRed", (0, 0, 0), 0.5, glow=(40, 1, 1))
NAV_W = surf("MI_NavWhite", (0, 0, 0), 0.5, glow=(40, 40, 44))
PIDS = surf("MI_PIDSPanel", (0.005, 0.005, 0.006), 0.2)
BUS_WHITE = surf("MI_BusWhite", (0.62, 0.64, 0.64), 0.3)
BUS_TEAL = surf("MI_BusTeal", (0.01, 0.2, 0.21), 0.35)
BUS_GLASS = surf("MI_BusGlass", (0.012, 0.014, 0.016), 0.06, glow=(0.42, 0.42, 0.38))
VISOR = surf("MI_BusVisor", (0.005, 0.005, 0.006), 0.2)
TYRE = surf("MI_Tyre", (0.015, 0.015, 0.015), 0.9)
CYAN = surf("MI_CyanLED", (0, 0, 0), 0.5, glow=(0.5, 9, 10))


# ---------- the night sky: an unlit dome (gradient, city-lit cloud, a few stars); the fog stops short of it ----------
def sky_material():
    path = f"{MAT_DIR}/M_NightSky"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    m = tools.create_asset("M_NightSky", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)

    def E(cls, x, y, **props):
        e = mel.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def C(a, b, ao="", bi=""):
        mel.connect_material_expressions(a, ao, b, bi)

    def tex(path, x, y):
        t = unreal.load_asset(path)
        cs = t.get_editor_property("compression_settings")
        st = unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if t.get_editor_property("srgb") else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
        if cs == unreal.TextureCompressionSettings.TC_MASKS:
            st = unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
        elif cs == unreal.TextureCompressionSettings.TC_GRAYSCALE:
            st = unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE if t.get_editor_property("srgb") else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE
        return E(unreal.MaterialExpressionTextureSample, x, y, texture=t, sampler_type=st)

    wp = E(unreal.MaterialExpressionWorldPosition, -2000, 0)
    cam = E(unreal.MaterialExpressionCameraPositionWS, -2000, 150)
    d = E(unreal.MaterialExpressionSubtract, -1800, 60)
    C(wp, d, "", "A"); C(cam, d, "", "B")
    n = E(unreal.MaterialExpressionNormalize, -1650, 60)
    C(d, n)
    z = E(unreal.MaterialExpressionComponentMask, -1500, 0, r=False, g=False, b=True, a=False)
    xy = E(unreal.MaterialExpressionComponentMask, -1500, 200, r=True, g=True, b=False, a=False)
    C(n, z); C(n, xy)
    h = E(unreal.MaterialExpressionSaturate, -1350, 0)
    C(z, h)
    hp = E(unreal.MaterialExpressionPower, -1200, 0, const_exponent=0.45)
    C(h, hp, "", "Base")
    hor = E(unreal.MaterialExpressionVectorParameter, -1200, -250, parameter_name="Horizon", default_value=unreal.LinearColor(0.30, 0.17, 0.09, 1))
    zen = E(unreal.MaterialExpressionVectorParameter, -1200, -100, parameter_name="Zenith", default_value=unreal.LinearColor(0.012, 0.018, 0.045, 1))
    grad = E(unreal.MaterialExpressionLinearInterpolate, -1000, -150)
    C(hor, grad, "", "A"); C(zen, grad, "", "B"); C(hp, grad, "", "Alpha")
    # clouds: the horizon-flattened sky plane, drifting
    zb = E(unreal.MaterialExpressionAdd, -1350, 300, const_b=0.22)
    C(z, zb, "", "A")
    proj = E(unreal.MaterialExpressionDivide, -1200, 250)
    C(xy, proj, "", "A"); C(zb, proj, "", "B")
    sc = E(unreal.MaterialExpressionMultiply, -1050, 250, const_b=0.22)
    C(proj, sc, "", "A")
    t = E(unreal.MaterialExpressionTime, -1200, 450)
    drift = E(unreal.MaterialExpressionMultiply, -1050, 450)
    dv = E(unreal.MaterialExpressionConstant2Vector, -1200, 550, r=0.004, g=0.0016)
    C(t, drift, "", "A"); C(dv, drift, "", "B")
    uv = E(unreal.MaterialExpressionAdd, -900, 300)
    C(sc, uv, "", "A"); C(drift, uv, "", "B")
    cl = tex("/Engine/EngineSky/T_Sky_Clouds_M", -750, 300)
    C(uv, cl, "", "UVs")
    cm = E(unreal.MaterialExpressionMultiply, -550, 300, const_b=1.4)
    C(cl, cm, "R", "A")
    fade = E(unreal.MaterialExpressionMultiply, -1200, 120, const_b=5.0)   # no cloud stretched along the horizon
    C(h, fade, "", "A")
    fades = E(unreal.MaterialExpressionSaturate, -1050, 120)
    C(fade, fades)
    cmask0 = E(unreal.MaterialExpressionMultiply, -400, 250)
    C(cm, cmask0, "", "A"); C(fades, cmask0, "", "B")
    cmask = E(unreal.MaterialExpressionSaturate, -250, 250)
    C(cmask0, cmask)
    cloud = E(unreal.MaterialExpressionVectorParameter, -400, 80, parameter_name="CloudGlow", default_value=unreal.LinearColor(0.15, 0.10, 0.07, 1))
    sky = E(unreal.MaterialExpressionLinearInterpolate, -100, 0)
    C(grad, sky, "", "A"); C(cloud, sky, "", "B"); C(cmask, sky, "", "Alpha")
    # a few stars through the gaps
    suv = E(unreal.MaterialExpressionMultiply, -900, 650, const_b=6.0)
    C(proj, suv, "", "A")
    st = tex("/Engine/EngineSky/T_Sky_Stars", -750, 650)
    C(suv, st, "", "UVs")
    gaps = E(unreal.MaterialExpressionOneMinus, -100, 400)
    C(cmask, gaps)
    s1 = E(unreal.MaterialExpressionMultiply, -550, 650, const_b=0.35)
    C(st, s1, "R", "A")
    s2 = E(unreal.MaterialExpressionMultiply, 50, 500)
    C(s1, s2, "", "A"); C(gaps, s2, "", "B")
    s3 = E(unreal.MaterialExpressionMultiply, 200, 500)
    C(s2, s3, "", "A"); C(h, s3, "", "B")
    total = E(unreal.MaterialExpressionAdd, 250, 0)
    C(sky, total, "", "A"); C(s3, total, "", "B")
    br = E(unreal.MaterialExpressionScalarParameter, 250, 200, parameter_name="Brightness", default_value=1.0)
    out = E(unreal.MaterialExpressionMultiply, 450, 0)
    C(total, out, "", "A"); C(br, out, "", "B")
    mel.connect_material_property(out, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_asset(path, only_if_is_dirty=False)
    return instance("MI_NightSky", m, scalars={"Brightness": SKY_BRIGHTNESS})


SKY_BRIGHTNESS = 2.0          # tuning knobs: the dome's glow, the haze's glow, lamp candelas
FOG_GLOW = (0.45, 0.30, 0.20)
LAMP_CD = 5200.0
DECK_CD = 320.0

# ---------- level: clear what this script and the old strip left ----------
world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
OLD = ("Road", "Kerb", "Pavement", "Frontage", "Frontage_Far", "RoadFar")
for a in actors.get_all_level_actors():
    lab, fol = a.get_actor_label(), str(a.get_folder_path())
    if fol.startswith(F) or lab in OLD or lab.startswith(("LampPost_", "LampHead_", "Sodium_", "Road_LaneMark", "Road_Car", "Road_Bus")):
        actors.destroy_actor(a)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}


def place(a, label, folder=F):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        c.set_editor_property("lighting_channels", STREET)
    return a


def box(label, lo, hi, mat, folder=F, mesh=CUBE, movable=False, shadows=True, collide=True):
    lo, hi = unreal.Vector(*lo), unreal.Vector(*hi)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, (lo + hi) * 0.5, unreal.Rotator())
    c = a.static_mesh_component
    c.set_static_mesh(mesh)
    a.set_actor_scale3d((hi - lo) * 0.01)
    c.set_material(0, mat)
    if movable:
        a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    if not shadows:
        c.set_editor_property("cast_shadow", False)
    if not collide:
        c.set_collision_profile_name("NoCollision")
    return place(a, label, folder)


def model(label, path, x, y, z=0.0, height=None, yaw=0.0, scale=None, folder=F, collide=False):
    """A mesh standing on z at x, y; uniform scale to `height` cm (or `scale`)."""
    m = unreal.load_asset(path)
    b = m.get_bounding_box()
    s = scale or (height / max(b.max.z - b.min.z, 1e-3) if height else 1.0)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z - b.min.z * s), unreal.Rotator(yaw=yaw))
    a.static_mesh_component.set_static_mesh(m)
    a.set_actor_scale3d(unreal.Vector(s, s, s))
    if not collide:
        a.static_mesh_component.set_collision_profile_name("NoCollision")
    return place(a, label, folder)


def light(cls, label, loc, rot, intensity, kelvin, radius=None, cone=None, shadows=True, folder=F):
    a = actors.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    c = a.get_component_by_class(unreal.LightComponent)
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", kelvin)
    c.set_editor_property("cast_shadows", shadows)
    if radius:
        c.set_editor_property("attenuation_radius", radius)
    if cone:
        c.set_editor_property("outer_cone_angle", cone)
        c.set_editor_property("inner_cone_angle", cone * 0.6)
    return place(a, label, folder)


def attach(child, parent):
    child.attach_to_actor(parent, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    return child


# ---------- the road: near carriageway (westbound, keep left), planted median, far carriageway, far pavement ----------
NEAR = (-2800, -2052)        # two lanes; the kerb lane is the bus bay
MED = (-3000, -2800)
FAR = (-3750, -3000)
FARPAVE = (-4100, -3762)
box("Ground", (-40000, -40000, -40), (40000, -1450, -25), VERGE, collide=False)
box("Road_Near", (X0, NEAR[0], -22), (X1, NEAR[1], -12), ASPHALT)
box("Road_Far", (X0, FAR[0], -22), (X1, FAR[1], -12), ASPHALT)
box("Kerb_Near", (X0, -2052, -12), (X1, -2040, 0), CONCRETE)
box("Pavement", (X0, -2040, -10), (X1, -1690, 0), PAVING)
box("Planter", (X0, -1690, 0), (X1, -1665, 40), CONCRETE)                 # a low planter edge behind the pavement
box("Verge_North", (X0, -1665, -10), (X1, -1450, 25), VERGE, collide=False)
box("Median", (X0, MED[0], -12), (X1, MED[1], 14), CONCRETE)
box("Median_Grass", (X0, MED[0] + 12, 14), (X1, MED[1] - 12, 16), VERGE, collide=False)
box("Kerb_Far", (X0, -3762, -12), (X1, -3750, 0), CONCRETE)
box("Pavement_Far", (X0, FARPAVE[0], -10), (X1, FARPAVE[1], 0), PAVING)
for y, name in ((-2425, "Near"), (-3375, "Far")):                            # dashed lane lines
    for x in range(X0 + 300, X1 - 300, 900):
        box(f"Lane_{name}_{x}", (x, y - 6, -11.9), (x + 300, y + 6, -11.5), LANE, collide=False, shadows=False)
for y in (-2062, -3740):                                                     # double yellow by both kerbs
    for dy in (0, 18):
        box(f"Yellow_{y}_{dy}", (X0, y - dy - 5, -11.9), (X1, y - dy + 5, -11.5), YELLOW, collide=False, shadows=False)
box("BusBay", (-3300, -2400, -11.9), (-1500, -2395, -11.5), YELLOW, collide=False, shadows=False)

# ---------- her block (Blk 214) and the next (Blk 216) behind the verge; void deck lit, corridors lit ----------
FLOOR_H, FLOORS, DECK_TOP = 280, 12, 420
for name, bx0, bx1 in (("Blk214", -6200, -700), ("Blk216", -400, 5200)):
    top = DECK_TOP + FLOOR_H * FLOORS
    box(f"{name}_Deck", (bx0, -1450, -10), (bx1, -300, 0), DECK)
    box(f"{name}_Back", (bx0, -330, 0), (bx1, -300, DECK_TOP), HDB)
    box(f"{name}_DeckCeiling", (bx0, -1450, DECK_TOP - 20), (bx1, -300, DECK_TOP), HDB)
    for x in range(bx0 + 150, bx1, 900):
        for y in (-1400, -700):
            p = box(f"{name}_Pillar_{x}_{y}", (x - 35, y - 35, 0), (x + 35, y + 35, DECK_TOP - 20), HDB)
            if col := streetlife.lsw("column"):   # the modelled column (plinth, arrises) seen; the box stays as its collision
                p.static_mesh_component.set_visibility(False)
                c = streetlife.fit(f"{name}_PillarModel_{x}_{y}", col, unreal.Vector(x, y, 0), 0, F, size=70)
                c.set_actor_scale3d(unreal.Vector(70 / 60, 70 / 60, (DECK_TOP - 20) / 300))
                for i, sl in enumerate(col.static_materials):
                    if str(sl.material_slot_name) == "Body":
                        c.static_mesh_component.set_material(i, HDB)
    box(f"{name}_Mass", (bx0, -1290, DECK_TOP), (bx1, -300, top), HDB)
    box(f"{name}_Roof", (bx0 - 20, -1480, top), (bx1 + 20, -280, top + 120), HDB)
    box(f"{name}_Band", (bx0 - 22, -1482, top + 40), (bx1 + 22, -278, top + 90), ACCENT, shadows=False)
    for f in range(FLOORS):
        zf = DECK_TOP + FLOOR_H * f
        box(f"{name}_Corridor{f}", (bx0, -1460, zf - 20), (bx1, -1290, zf), HDB)
        box(f"{name}_Parapet{f}", (bx0, -1460, zf), (bx1, -1448, zf + 105), ACCENT if f % 4 == 3 else HDB)
        box(f"{name}_Tubes{f}", (bx0 + 30, -1330, zf + FLOOR_H - 34), (bx1 - 30, -1322, zf + FLOOR_H - 30), TUBE, shadows=False, collide=False)
        for x in range(bx0 + 200, bx1 - 300, 500):                       # windows and doors along the corridor
            r = rng.random()
            mat = WARM if r < 0.34 else COOL if r < 0.46 else DARKWIN
            box(f"{name}_Win{f}_{x}", (x, -1296, zf + 95), (x + 140, -1288, zf + 215), mat, shadows=False, collide=False)
    for x in range(bx0 + 300, bx1 - 300, 1200):                           # the void deck's tubes, and their light
        if tube := streetlife.lsw("batten"):    # a batten fitting under the slab (tools/blender/fixtures.py)
            streetlife.fit(f"{name}_DeckTube_{x}", tube, unreal.Vector(x + 75, -894, DECK_TOP - 26), 90, F)
        else:
            box(f"{name}_DeckTube_{x}", (x, -900, DECK_TOP - 26), (x + 150, -888, DECK_TOP - 21), TUBE, shadows=False, collide=False)
    lobby = (bx0 + bx1) / 2
    if lift := streetlife.lsw("lift_doors"):   # two lifts in the back wall, facing the street (tools/blender/structures.py)
        for i, dx in enumerate((-80, 80)):
            streetlife.fit(f"{name}_LiftDoors{i}", lift, unreal.Vector(lobby + dx, -337.5, 0), -90, F)
    else:
        box(f"{name}_LiftDoors", (lobby - 160, -332, 0), (lobby + 160, -326, 230), STEEL)
    box(f"{name}_LiftSign", (lobby - 60, -333, 245), (lobby + 60, -326, 275), CYAN, shadows=False, collide=False)
    if boxes := streetlife.lsw("letterboxes"):
        for i in range(4):
            streetlife.fit(f"{name}_Letterboxes{i}", boxes, unreal.Vector(lobby + 462 + 125 * i, -350, 0), -90, F, along=(0, 0, 20))
    else:
        box(f"{name}_Letterboxes", (lobby + 400, -345, 40), (lobby + 900, -330, 200), ACCENT)
    deck_lights = [x for x in range(bx0 + 375, bx1 - 300, 1200) if -5000 < x < 0]
    for x in deck_lights:
        light(unreal.RectLight, f"{name}_DeckLight_{x}", (x, -900, DECK_TOP - 30), (-90, 0, 0), DECK_CD, 5200, radius=1500, shadows=False)
    gable = actors.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(bx0 - 2, -880, top - 520), unreal.Rotator(yaw=180))
    tr = gable.get_component_by_class(unreal.TextRenderComponent)
    tr.set_editor_property("text", unreal.Text(name[3:]))
    tr.set_editor_property("world_size", 420.0)
    tr.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    tr.set_editor_property("text_render_color", unreal.Color(60, 205, 220, 255))
    place(gable, f"{name}_Number")

box("LiftCore", (-720, -1250, 0), (-380, -300, DECK_TOP + FLOOR_H * FLOORS + 300), HDB)   # joins the blocks: the flat stays out of sight

# ---------- the far side: trees, a park, an MRT viaduct, more blocks in the haze ----------
JAC = "/Game/PolyHaven/Models/jacaranda_tree/"
SHRUBS = ["/Game/PolyHaven/Models/shrub_02/shrub_02/StaticMeshes/shrub_02_a", "/Game/PolyHaven/Models/shrub_02/shrub_02/StaticMeshes/shrub_02_c",
          "/Game/PolyHaven/Models/shrub_04/shrub_04/StaticMeshes/shrub_04"]
tree_mesh = unreal.load_asset("/Game/PolyHaven/Models/jacaranda_tree/jacaranda_tree/StaticMeshes/jacaranda_tree")
# Nanite stays on (nanite_polyhaven.py): the tree is 3.86M triangles and its leaf cut-outs draw through a Nanite-flagged
# masked parent; turning it off here put ~330M triangles a frame on every street map (17 fps)
bb = tree_mesh.get_bounding_box()
say("tree size", round(bb.max.x - bb.min.x), round(bb.max.y - bb.min.y), round(bb.max.z - bb.min.z))
trees = []
for x in range(X0 + 500, X1, 1300):                                        # north verge, clear of the shelter and the man
    if not -2900 < x < -1700:
        trees.append((x + rng.uniform(-200, 200), -1560))
for x in range(X0 + 900, X1, 1500):
    trees.append((x, -2900))
for x in range(X0 + 300, X1, 1100):
    trees.append((x + rng.uniform(-150, 150), -4350))
for i in range(40):
    trees.append((rng.uniform(-16000, 11000), rng.uniform(-5600, -8600)))
for i, (x, y) in enumerate(trees):
    model(f"Tree{i}", JAC + "jacaranda_tree/StaticMeshes/jacaranda_tree", x, y, 0, height=rng.uniform(900, 1300), yaw=rng.uniform(0, 360))
for i, x in enumerate(range(X0 + 400, X1, 700)):
    if (x // 700) % 3:
        model(f"Shrub{i}", rng.choice(SHRUBS), x + rng.uniform(-150, 150), -2900 + rng.uniform(-50, 50), 14, height=rng.uniform(70, 120), yaw=rng.uniform(0, 360))
VIA_Y, VIA_Z = -6400, 950
box("Viaduct_Deck", (-40000, VIA_Y - 450, VIA_Z), (40000, VIA_Y + 450, VIA_Z + 140), CONCRETE)
box("Viaduct_Parapet", (-40000, VIA_Y + 430, VIA_Z + 140), (40000, VIA_Y + 450, VIA_Z + 240), CONCRETE)
for x in range(-36000, 40000, 3000):
    box(f"Viaduct_Pier_{x}", (x - 90, VIA_Y - 120, 0), (x + 90, VIA_Y + 120, VIA_Z), CONCRETE)
for name, bx0, by0, bx1, by1, h in (("BlkFar1", 9000, -9000, 13500, -7900, 3600), ("BlkFar2", -17000, -8200, -12500, -7100, 4200),
                                     ("BlkFar3", 15000, -2600, 16200, 2400, 3900), ("BlkFar4", -21000, -1500, -19800, 3800, 3300)):
    box(name, (bx0, by0, 0), (bx1, by1, h), HDB)
    for z in range(DECK_TOP, h - 200, FLOOR_H):
        box(f"{name}_Tubes{z}", (bx0 - 2, by1 - 6 if by1 < 0 else by0, z + 240), (bx1 + 2, (by1 + 2) if by1 < 0 else by0 + 6, z + 248), TUBE, shadows=False, collide=False)

# ---------- street furniture: LED lamps both sides and on the median, bins, a switch box, a manhole, the PIDS ----------
def lamp(label, x, y, toward, real):
    """An LED lamp post at (x, y) with its arm reaching toward the road (toward = +1 north, -1 south)."""
    if post := streetlife.lsw("street_lamp"):   # tools/blender/street.py: the pole 30 cm in from its back, the head 1 m out
        streetlife.fit(f"{label}_Post", post, unreal.Vector(x, y, 0), 90 * toward, F, along=(50, 0, 0))
        hy = y + toward * 97
    else:
        box(f"{label}_Pole", (x - 8, y - 8, 0), (x + 8, y + 8, 880), STEEL, mesh=CYL)
        box(f"{label}_Arm", (x - 5, min(y, y + toward * 160), 862), (x + 5, max(y, y + toward * 160), 872), STEEL)
        hy = y + toward * 160
        box(f"{label}_Head", (x - 40, hy - 14, 850), (x + 40, hy + 14, 866), STEEL)
        box(f"{label}_LED", (x - 34, hy - 9, 846), (x + 34, hy + 9, 850), LED, shadows=False, collide=False)
    if real:
        light(unreal.SpotLight, f"{label}_Light", (x, hy, 840), (-90, 0, 0), LAMP_CD, 4000, radius=2600, cone=62, shadows=real == 2)


for x in range(-8500, X1, 2500):
    lamp(f"LampN_{x}", x, -2015, -1, 2 if -4800 < x < 200 else 0)
for x in range(-7250, X1, 2500):
    lamp(f"LampMa_{x}", x, -2860, 1, 1 if -5000 < x < 500 else 0)
    lamp(f"LampMb_{x}", x, -2940, -1, 0)
for x in range(-9750, X1, 2500):
    lamp(f"LampS_{x}", x, -3800, 1, 0)
TRASH = "/Game/PolyHaven/Models/metal_trash_can/metal_trash_can/StaticMeshes/"
for i, x in enumerate((-3350, -800)):
    for part in ("metal_trash_can", "metal_trash_can_lid", "metal_trash_can_handle_left", "metal_trash_can_handle_right"):
        model(f"Bin{i}_{part}", TRASH + part, x, -1730, 0, scale=1.0, yaw=90)
model("SwitchBox", "/Game/PolyHaven/Models/utility_box_01/utility_box_01/StaticMeshes/utility_box_01", -3700, -1720, 0, height=140, yaw=180, collide=True)
model("Manhole", "/Game/PolyHaven/Models/water_manhole_cover/water_manhole_cover/StaticMeshes/water_manhole_cover", -1750, -1880, 0, scale=1.0)
model("Manhole_Frame", "/Game/PolyHaven/Models/water_manhole_cover/water_manhole_cover/StaticMeshes/water_manhole_cover_frame", -1750, -1880, 0, scale=1.0)
# the arrival board on its post at the shelter's west end, and a lit ad screen at its east end
LINE_Y, LINE_Z, LINE_DZ, LINE_SIZE = -1791, 254, 14, 11.0
if pids := streetlife.lsw("pids"):            # tools/blender/transit.py: its dark face toward the road, the lines in front
    streetlife.fit("PIDS", pids, unreal.Vector(-2610, -1785, 0), -90, F)
    LINE_Y, LINE_Z, LINE_DZ, LINE_SIZE = -1788.5, 253, 12.5, 10.0   # on its screen (204..257 cm, 2.7 cm proud of the post)
else:
    box("PIDS_Post", (-2615, -1780, 0), (-2605, -1770, 250), STEEL)
    box("PIDS", (-2660, -1790, 200), (-2560, -1784, 262), PIDS, shadows=False)
for i, line in enumerate(("NEXT BUS", "23    Arr", "67    4 min", "961   11 min")):
    t = actors.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(-2652, LINE_Y, LINE_Z - i * LINE_DZ), unreal.Rotator(yaw=-90))
    tr = t.get_component_by_class(unreal.TextRenderComponent)
    tr.set_editor_property("text", unreal.Text(line))
    tr.set_editor_property("world_size", LINE_SIZE)
    tr.set_editor_property("text_render_color", unreal.Color(255, 176, 40, 255) if i else unreal.Color(200, 200, 200, 255))
    place(t, f"PIDS_Line{i}")

if tube := streetlife.lsw("batten"):          # the shelter's own tube light (tools/blender/fixtures.py)
    streetlife.fit("ShelterTube", tube, unreal.Vector(-2430, -1830, 234), 90, F)
else:
    box("ShelterTube", (-2500, -1835, 236), (-2360, -1825, 240), TUBE, shadows=False, collide=False)
light(unreal.SpotLight, "ShelterLight", (-2430, -1830, 230), (-90, 0, 0), 450.0, 4300, radius=600, cone=75)   # its pole shadows on the paving

# ---------- the bus she got off: a 12 m electric bus in place of build_evening's box (EveningDirector drives "Bus") ----------
bus = by_label["Bus"]
for a in actors.get_all_level_actors():
    if a.get_actor_label() == "Bus_Windows":
        actors.destroy_actor(a)
bus.set_actor_location(unreal.Vector(-2150, -2275, 139), False, False)
bus.set_actor_scale3d(unreal.Vector(1, 1, 1))
bus.static_mesh_component.set_static_mesh(None)
streetlife.bus("Bus", unreal.Vector(-2150, -2275, -12), 180, F, parent=bus)   # front west, doors on the kerb (+Y)

# ---------- the sky, the moon, the fog, the ambient light, the street's exposure ----------
sky_mi = sky_material()
dome_mesh = unreal.load_asset("/Engine/EngineSky/SM_SkySphere")
dbb = dome_mesh.get_bounding_box()
dome = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(-2000, -2000, 0), unreal.Rotator())
dome.static_mesh_component.set_static_mesh(dome_mesh)
r = max(dbb.max.x - dbb.min.x, 1) / 2
dome.set_actor_scale3d(unreal.Vector(1, 1, 1) * (60000.0 / r))
dome.static_mesh_component.set_material(0, sky_mi)
dome.static_mesh_component.set_editor_property("cast_shadow", False)
dome.static_mesh_component.set_collision_profile_name("NoCollision")
place(dome, "NightSky")
moonlight = by_label.get("Moonlight")
mdir = unreal.Vector(0.70, -0.42, 0.58)
mdir = mdir * (1.0 / math.sqrt(mdir.x ** 2 + mdir.y ** 2 + mdir.z ** 2))
if moonlight:
    fwd = mdir * -1.0
    moonlight.set_actor_rotation(unreal.Rotator(pitch=math.degrees(math.asin(fwd.z)), yaw=math.degrees(math.atan2(fwd.y, fwd.x))), False)
    mc = moonlight.get_component_by_class(unreal.LightComponent)
    mc.set_editor_property("intensity", 0.5)
moon_at = unreal.Vector(-2000, -2000, 0) + mdir * 52000.0
moon = box("Moon", (moon_at.x - 900, moon_at.y - 900, moon_at.z - 900), (moon_at.x + 900, moon_at.y + 900, moon_at.z + 900), MOON, mesh=SPHERE, shadows=False, collide=False)
fog = next((a for a in actors.get_all_level_actors() if isinstance(a, unreal.ExponentialHeightFog)), None)
if fog:
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    say("fog was", fc.get_editor_property("fog_density"), fc.get_editor_property("fog_inscattering_luminance"), fc.get_editor_property("start_distance"))
    fc.set_editor_property("fog_cutoff_distance", 45000.0)     # the moon (520 m) and the dome (600 m) stay clear of it
    fc.set_editor_property("start_distance", 2000.0)
    fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(*FOG_GLOW, 1))
sky = actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(-2000, -2000, 600), unreal.Rotator())
sc_ = sky.get_component_by_class(unreal.SkyLightComponent)
sc_.set_mobility(unreal.ComponentMobility.MOVABLE)
sc_.set_editor_property("real_time_capture", False)   # captured once at load (streetlife.sky: real time went black indoors)
sc_.set_editor_property("sky_distance_threshold", 30000.0)   # the dome (600 m) is the sky, the street is not
sc_.set_editor_property("intensity", 1.0)
place(sky, "SkyGlow")
post = by_label.get("Post")   # the flat's grade (fixed exposure) stays; the street is lit up to it instead
if post:
    s = post.settings
    say("post exposure", s.get_editor_property("auto_exposure_method"), s.get_editor_property("auto_exposure_bias"))

# ---------- keep her on the near pavement ----------
for name, lo, hi in (("Wall_Kerb", (-4600, -2075, 0), (-200, -2052, 400)), ("Wall_Verge", (-4600, -1690, 0), (-200, -1665, 400)),
                     ("Wall_West", (-4625, -2075, 0), (-4600, -1665, 400)), ("Wall_East", (-200, -2075, 0), (-175, -1665, 400))):
    w = box(name, lo, hi, CONCRETE, shadows=False)
    w.set_actor_hidden_in_game(True)

# ---------- traffic: cars both ways (headlamps and tail lamps ride along), an MRT train, a drone ----------
CARS = ["/Game/ConceptCar/Car/SM_AutomotiveTP_Car"]
FRONT = {CARS[0]: 1}   # +1: the mesh's nose points along +X
cb = unreal.load_asset(CARS[0]).get_bounding_box()
say("car", cb.min, cb.max)
paint = unreal.load_asset("/Game/ConceptCar/Car/Assets/MI_CarPaint")
slots = unreal.load_asset(CARS[0]).get_editor_property("static_materials")
PAINT_SLOT = next(i for i, m in enumerate(slots) if m.get_editor_property("material_interface") == paint)
PAINTS = [instance(f"MI_CarPaint_{k}", paint, {"PaintColor": (*v, 1)}) for k, v in
          (("Pearl", (0.7, 0.7, 0.72)), ("Graphite", (0.03, 0.03, 0.035)), ("Teal", (0.0, 0.18, 0.2)), ("Crimson", (0.35, 0.01, 0.015)), ("Silver", (0.4, 0.42, 0.45)))]


def vehicle(label, path, lane_y, heading, start_phase, period, gap):
    """A car on lane_y driving heading (+1 east, -1 west) from one end of the road to the other."""
    m = unreal.load_asset(path)
    b = m.get_bounding_box()
    length, width = b.max.x - b.min.x, b.max.y - b.min.y
    yaw = 0 if heading * FRONT[path] > 0 else 180
    x_from = X0 - 1500 if heading > 0 else X1 + 1500
    a = actors.spawn_actor_from_class(unreal.AmbientMotion, unreal.Vector(x_from, lane_y, -12 - b.min.z), unreal.Rotator(yaw=yaw))
    a.set_editor_property("mode", unreal.AmbientMotionKind.PASS)
    sm = a.get_component_by_class(unreal.StaticMeshComponent)
    sm.set_static_mesh(m)
    sm.set_material(PAINT_SLOT, PAINTS[sum(map(ord, label)) % len(PAINTS)])
    a.set_editor_property("offset", unreal.Vector(heading * (X1 - X0 + 3000), 0, 0))
    a.set_editor_property("period", period)
    a.set_editor_property("gap", gap)
    a.set_editor_property("phase", start_phase)
    a.set_editor_property("rate", 0.0)
    place(a, label)
    nose, tail = x_from + heading * (b.max.x - 3), x_from + heading * (b.min.x + 3)   # the mesh's nose is +X
    zc = -12 + (b.max.z - b.min.z) * 0.42
    for side in (-1, 1):
        attach(box(f"{label}_Head{side}", (nose - 4, lane_y + side * width * 0.36 - 14, zc - 5), (nose + 4, lane_y + side * width * 0.36 + 14, zc + 5),
                   HEAD, movable=True, shadows=False, collide=False), a)
        attach(box(f"{label}_Tail{side}", (tail - 4, lane_y + side * width * 0.38 - 16, zc - 2), (tail + 4, lane_y + side * width * 0.38 + 16, zc + 6),
                   TAIL, movable=True, shadows=False, collide=False), a)
    beam = light(unreal.SpotLight, f"{label}_Beam", (nose + heading * 10, lane_y, zc), (-6, 0 if heading > 0 else 180, 0), 9000.0, 5600,
                 radius=3000, cone=32, shadows=False)
    beam.get_component_by_class(unreal.LightComponent).set_editor_property("lighting_channels", BEAM)
    beam.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    attach(beam, a)
    return a


LANE_W1, LANE_E1, LANE_E2 = -2612, -3190, -3560
road_len_s = (X1 - X0 + 3000) / 1400.0                           # 50 km/h
vehicle("CarW1", CARS[0], LANE_W1, -1, 0.0, road_len_s, 6.0)
vehicle("CarW2", CARS[0], LANE_W1, -1, -11.0, road_len_s * 0.9, 9.0)
vehicle("CarE1", CARS[0], LANE_E1, 1, -3.0, road_len_s * 0.95, 7.0)
vehicle("CarE2", CARS[0], LANE_E2, 1, -9.0, road_len_s * 1.1, 5.0)
vehicle("CarE3", CARS[0], LANE_E1, 1, -17.0, road_len_s, 12.0)

if streetlife.lsw("mrt_car") and streetlife.lsw("mrt_cab"):   # four modelled cars (tools/blender/transit.py), nose first
    nose = unreal.Vector(-37400, VIA_Y, VIA_Z + 150)
    streetlife.train("MRT_Train", nose, nose + unreal.Vector(84000, 0, 0), period=30.0, gap=25.0, phase=-4.0, folder=F)
else:
    train = actors.spawn_actor_from_class(unreal.AmbientMotion, unreal.Vector(-42000, VIA_Y, VIA_Z + 140 + 190), unreal.Rotator())
    train.set_editor_property("mode", unreal.AmbientMotionKind.PASS)
    tm = train.get_component_by_class(unreal.StaticMeshComponent)
    tm.set_static_mesh(CUBE)
    tm.set_material(0, TRAIN)
    train.set_actor_scale3d(unreal.Vector(92, 3.2, 3.6))
    train.set_editor_property("offset", unreal.Vector(84000, 0, 0))
    train.set_editor_property("period", 30.0)
    train.set_editor_property("gap", 25.0)
    train.set_editor_property("phase", -4.0)
    place(train, "MRT_Train")
    attach(box("MRT_Windows", (-46400, VIA_Y - 162, VIA_Z + 140 + 200), (-37600, VIA_Y + 162, VIA_Z + 140 + 290), TRAINWIN, movable=True, shadows=False, collide=False), train)

drone = actors.spawn_actor_from_class(unreal.AmbientMotion, unreal.Vector(-16000, -5200, 5200), unreal.Rotator(yaw=12))
drone.set_editor_property("mode", unreal.AmbientMotionKind.PASS)
dm = drone.get_component_by_class(unreal.StaticMeshComponent)
dm.set_static_mesh(SPHERE)
dm.set_material(0, STEEL)
drone.set_actor_scale3d(unreal.Vector(2.2, 2.2, 0.7))
drone.set_editor_property("offset", unreal.Vector(30000, 7000, 600))
drone.set_editor_property("period", 40.0)
drone.set_editor_property("gap", 30.0)
drone.set_editor_property("phase", -2.0)
place(drone, "Drone")
for i, (dx, dy, mat) in enumerate(((120, 0, NAV_W), (-120, 0, NAV_R), (0, 120, NAV_R), (0, -120, NAV_W))):
    attach(box(f"Drone_Nav{i}", (-16000 + dx - 10, -5200 + dy - 10, 5190), (-16000 + dx + 10, -5200 + dy + 10, 5210), mat, mesh=SPHERE,
               movable=True, shadows=False, collide=False), drone)

# ---------- people: two waiting at the stop, one crossing the void deck, two on the far pavement ----------
spawn = []
for who, label, loc, yaw in (("Vivian", "WaitingA", (-2700, -1775, 0), -80), ("Kelvin", "WaitingB", (-2860, -1880, 0), -100)):
    a = spawn_cast(actors, who, label, unreal.Vector(*loc), unreal.Rotator(yaw=yaw), IDLE)
    place(a, label)
for who, label, pts, speed in (("Jorge", "DeckWalker", [(-5600, -950), (-900, -1000)], 85.0),
                               ("Lani", "FarWalkerA", [(-9000, -3930), (4000, -3930)], 95.0),
                               ("Jorge", "FarWalkerB", [(3000, -3880), (-8000, -3880)], 90.0)):
    a = actors.spawn_actor_from_class(unreal.AmbientWalker, unreal.Vector(pts[0][0], pts[0][1], 0), unreal.Rotator())
    a.set_editor_property("points", [unreal.Vector(x, y, 0) for x, y in pts])
    a.set_editor_property("speed", speed)
    a.set_editor_property("pause", 2.0)
    a.set_editor_property("meta_human_class", cast_class(who))
    place(a, label)

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
say("built", len([a for a in actors.get_all_level_actors() if str(a.get_folder_path()).startswith(F)]), "actors;", len(trees), "trees")
