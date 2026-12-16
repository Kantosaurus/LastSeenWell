"""The living city around a set, shared by chapter_kit and patch_prologue_street.py: a night or day sky (an unlit dome
with drifting cloud, a moon at night, a sky light), cars that pass with their lamps lit (Epic's concept car in five
paints), a 12 m electric bus and an MRT train built from engine shapes, and a drone crossing the night. Movers are
AmbientMotion (Pass) actors; their parts ride on them (attached) and hide with them.
Import only inside Unreal's Python. Everything goes into the level being edited."""
import math

import unreal

MAT_DIR = "/Game/Prologue/Materials"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder")
SPHERE = unreal.load_asset("/Engine/BasicShapes/Sphere")
CAR = "/Game/ConceptCar/Car/SM_AutomotiveTP_Car"   # nose along +X
PAINTS = (("Pearl", (0.7, 0.7, 0.72)), ("Graphite", (0.03, 0.03, 0.035)), ("Teal", (0.0, 0.18, 0.2)),
          ("Crimson", (0.35, 0.01, 0.015)), ("Silver", (0.4, 0.42, 0.45)))
SKY_RADIUS = 60000.0
SKIES = {  # mode: dome colours (horizon, zenith, cloud), brightness, stars, sky light intensity, moon
    "night": ((0.30, 0.17, 0.09), (0.012, 0.018, 0.045), (0.15, 0.10, 0.07), 2.0, 0.35, 1.0, True),
    "day": ((0.72, 0.80, 0.88), (0.16, 0.34, 0.68), (0.95, 0.95, 0.97), 6.0, 0.0, 1.5, False),
}
_mats = {}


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
    """A flat M_Surface colour (emissive when glow is given), made once per session."""
    if name not in _mats:
        v = {"Color": (*color, 1)}
        if glow:
            v["Emissive"] = (*glow, 1)
        _mats[name] = instance(name, unreal.load_asset(f"{MAT_DIR}/M_Surface"), v, {"Roughness": rough, "Metallic": metal})
    return _mats[name]


def m(key):
    """The street's shared colours."""
    return {
        "white": lambda: surf("MI_BusWhite", (0.62, 0.64, 0.64), 0.3),
        "teal": lambda: surf("MI_BusTeal", (0.01, 0.2, 0.21), 0.35),
        "glass": lambda: surf("MI_BusGlass", (0.012, 0.014, 0.016), 0.06, glow=(0.42, 0.42, 0.38)),
        "visor": lambda: surf("MI_BusVisor", (0.005, 0.005, 0.006), 0.2),
        "tyre": lambda: surf("MI_Tyre", (0.015, 0.015, 0.015), 0.9),
        "cyan": lambda: surf("MI_CyanLED", (0, 0, 0), 0.5, glow=(0.5, 9, 10)),
        "head": lambda: surf("MI_HeadGlow", (0, 0, 0), 0.3, glow=(40, 39, 36)),
        "tail": lambda: surf("MI_TailGlow", (0, 0, 0), 0.3, glow=(30, 0.6, 0.4)),
        "steel": lambda: surf("MI_LampSteel", (0.2, 0.21, 0.22), 0.35, 1.0),
        "train": lambda: surf("MI_TrainBody", (0.6, 0.62, 0.64), 0.3, 1.0),
        "trainwin": lambda: surf("MI_TrainWindows", (0.02, 0.02, 0.02), 0.2, glow=(2.4, 2.6, 2.9)),
        "moon": lambda: surf("MI_MoonGlow", (0, 0, 0), 1.0, glow=(9, 9.3, 10)),
        "navr": lambda: surf("MI_NavRed", (0, 0, 0), 0.5, glow=(40, 1, 1)),
        "navw": lambda: surf("MI_NavWhite", (0, 0, 0), 0.5, glow=(40, 40, 44)),
    }[key]()


# Headlamp beams light channel 2 only, and everything built here (the street, its cars, the city) takes channel 2 as well
# as 0: the beams carry no shadows, and on channel 0 they shone through the walls of the rooms beside the road (a white
# cone sweeping Ch21's farewell room, the Ch14 lab washing out as traffic went by)
STREET = unreal.LightingChannels(channel0=True, channel1=False, channel2=True)
BEAM = unreal.LightingChannels(channel0=False, channel1=False, channel2=True)


def place(a, label, folder):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        c.set_editor_property("lighting_channels", STREET)
    return a


def attach(child, parent):
    child.attach_to_actor(parent, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    return child


def part(label, origin, yaw, centre, size, mat, folder, parent=None, mesh=None, roll=0.0, shadows=True):
    """A box (or mesh) of `size` cm centred at `centre`, both in the frame of origin turned by yaw; riding on parent."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    lx, ly, lz = centre
    at = unreal.Vector(origin.x + lx * c - ly * s, origin.y + lx * s + ly * c, origin.z + lz)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, at, unreal.Rotator(roll=roll, pitch=0, yaw=yaw))
    sm = a.static_mesh_component
    sm.set_static_mesh(mesh or CUBE)
    sm.set_material(0, mat)
    sm.set_collision_profile_name("NoCollision")
    if not shadows:
        sm.set_editor_property("cast_shadow", False)
    a.set_actor_scale3d(unreal.Vector(*size) * 0.01)
    a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    place(a, label, folder)
    return attach(a, parent) if parent else a


def lsw(kind):
    """The model tools/blender made for `kind`, imported to /Game/Custom/Models/lsw_<kind>, or None before it is."""
    path = f"/Game/Custom/Models/lsw_{kind}"
    for p in eal.list_assets(path, recursive=True, include_folder=False) if eal.does_directory_exist(path) else ():
        if isinstance(m := unreal.load_asset(p.split(".")[0]), unreal.StaticMesh):
            return m
    return None


def fit(label, mesh, origin, yaw, folder, parent=None, along=(0.0, 0.0, 0.0), size=None):
    """A Blender model (front -Y, so +Y here) standing on origin with its front toward yaw, the middle of its footprint
    `along` (forward, right, up cm) from origin; scaled uniformly so its length is `size` cm (else as built)."""
    b = mesh.get_bounding_box()
    s = size / max(b.max.y - b.min.y, 1e-3) if size else 1.0
    cx, cy = (b.min.x + b.max.x) / 2 * s, (b.min.y + b.max.y) / 2 * s   # the footprint's middle, model frame
    c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    f, r, u = along
    # the model's +Y (its front) turns to yaw: model x -> -(forward right) ... its (cx, cy) lands at origin + along
    ax = origin.x + f * c - r * n - (cy * c + cx * n)
    ay = origin.y + f * n + r * c - (cy * n - cx * c)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(ax, ay, origin.z + u - b.min.z * s), unreal.Rotator(yaw=yaw - 90))
    sm = a.static_mesh_component
    sm.set_static_mesh(mesh)
    sm.set_collision_profile_name("NoCollision")
    a.set_actor_scale3d(unreal.Vector(s, s, s))
    place(a, label, folder)
    if not parent:
        return a
    a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    return attach(a, parent)


def mover(label, start, end, period, gap, phase, folder, dwell=0.0, mesh=None, yaw=None):
    """An AmbientMotion that passes from start to end (world vectors), facing its way unless yaw is given."""
    d = end - start
    a = actors.spawn_actor_from_class(unreal.AmbientMotion, start, unreal.Rotator(yaw=math.degrees(math.atan2(d.y, d.x)) if yaw is None else yaw))
    a.set_editor_property("mode", unreal.AmbientMotionKind.PASS)
    a.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(mesh)
    for k, v in (("offset", d), ("period", float(period)), ("gap", float(gap)), ("phase", float(phase)), ("dwell", float(dwell)), ("rate", 0.0)):
        a.set_editor_property(k, v)
    return place(a, label, folder)


# ---------------- cars ----------------
def car(label, start, end, period, gap=8.0, phase=0.0, folder="Life", beam=True, paint=None):
    """A concept car driving from start to end (ground-level points) with its headlamps and tail lamps lit."""
    mesh = unreal.load_asset(CAR)
    b = mesh.get_bounding_box()
    start = unreal.Vector(start.x, start.y, start.z - b.min.z)
    end = unreal.Vector(end.x, end.y, start.z)
    a = mover(label, start, end, period, gap, phase, folder, mesh=mesh)
    a.get_component_by_class(unreal.StaticMeshComponent).set_collision_profile_name("NoCollision")
    base = unreal.load_asset("/Game/ConceptCar/Car/Assets/MI_CarPaint")
    slot = next(i for i, s in enumerate(mesh.get_editor_property("static_materials")) if s.get_editor_property("material_interface") == base)
    name, col = PAINTS[paint if paint is not None else sum(map(ord, label)) % len(PAINTS)]
    a.get_component_by_class(unreal.StaticMeshComponent).set_material(slot, instance(f"MI_CarPaint_{name}", base, {"PaintColor": (*col, 1)}))
    yaw, ground = a.get_actor_rotation().yaw, unreal.Vector(start.x, start.y, start.z + b.min.z)
    w, zc = b.max.y - b.min.y, (b.max.z - b.min.z) * 0.42
    for side in (-1, 1):
        part(f"{label}_Head{side}", ground, yaw, (b.max.x - 3, side * w * 0.36, zc), (8, 28, 10), m("head"), folder, a, shadows=False)
        part(f"{label}_Tail{side}", ground, yaw, (b.min.x + 3, side * w * 0.38, zc + 2), (8, 32, 8), m("tail"), folder, a, shadows=False)
    if beam:
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        at = unreal.Vector(ground.x + (b.max.x + 10) * c, ground.y + (b.max.x + 10) * s, ground.z + zc)
        lamp = actors.spawn_actor_from_class(unreal.SpotLight, at, unreal.Rotator(pitch=-6, yaw=yaw, roll=0))
        lc = lamp.get_component_by_class(unreal.LightComponent)
        for k, v in (("intensity", 9000.0), ("use_temperature", True), ("temperature", 5600.0), ("cast_shadows", False),
                     ("attenuation_radius", 3000.0), ("outer_cone_angle", 32.0), ("inner_cone_angle", 19.0), ("lighting_channels", BEAM)):
            lc.set_editor_property(k, v)
        lamp.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        attach(place(lamp, f"{label}_Beam", folder), a)
    return a


# ---------------- the bus ----------------
def bus(label, origin, yaw, folder, parent=None, route="23   INTERCHANGE"):
    """A 12 m electric bus standing at origin (ground, its centre), front toward yaw, doors on its left (the kerb, keep
    left). Its parts ride on parent (an actor something already moves, such as the Prologue's "Bus"), else on a new
    actor at origin. Returns the parent."""
    if parent is None:
        parent = place(actors.spawn_actor_from_class(unreal.Actor, origin, unreal.Rotator(yaw=yaw)), label, folder)
    L, W = 1100, 250
    F, R = L / 2, -L / 2              # local frame: +X the front, +Y its right, so the doors (its left) are at -Y
    front, side = ((F + 6, 0, 262), 15.0), ((F - 200, -W / 2 - 4, 128), 18.0)
    if body := lsw("bus"):            # tools/blender/transit.py: doors on its left; the text sits on its sign planes
        fit(f"{label}_Body", body, origin, yaw, folder, parent)
        front, side = ((568.5, 0, 262), 15.0), ((350, -121.5, 248), 16.0)
    else:
        _bus_boxes(label, origin, yaw, folder, parent, L, W, F, R)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for text, ((lx, ly, lz), size), turn in ((route, front, 0), (route.split()[0], side, -90)):
        t = actors.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(origin.x + lx * c - ly * s, origin.y + lx * s + ly * c, origin.z + lz),
                                          unreal.Rotator(yaw=yaw + turn))
        tr = t.get_component_by_class(unreal.TextRenderComponent)
        tr.set_editor_property("text", unreal.Text(text))
        tr.set_editor_property("world_size", size)
        tr.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        tr.set_editor_property("text_render_color", unreal.Color(255, 170, 30, 255))
        t.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        attach(place(t, f"{label}_Sign{turn}", folder), parent)
    return parent


def _bus_boxes(label, origin, yaw, folder, parent, L, W, F, R):
    """The bus from engine shapes, while lsw_bus is not imported."""
    axles, wr = (F - 260, R + 300), 50

    def p(n, lo, hi, mat, **kw):
        centre = tuple((a + b) / 2 for a, b in zip(lo, hi))
        size = tuple(abs(b - a) for a, b in zip(lo, hi))
        return part(f"{label}_{n}", origin, yaw, centre, size, m(mat), folder, parent, **kw)

    edges = [R] + [v for ax in sorted(axles) for v in (ax - wr - 12, ax + wr + 12)] + [F]
    for i in range(0, len(edges), 2):                                    # the skirt, open over the wheels
        p(f"Skirt{i}", (edges[i], -W / 2, 14), (edges[i + 1], W / 2, 112), "white")
        p(f"Sill{i}", (edges[i], -W / 2 - 1, 14), (edges[i + 1], W / 2 + 1, 30), "teal")
    p("Waist", (R, -W / 2, 112), (F, W / 2, 152), "white")
    p("Glass", (R + 6, -W / 2 + 2, 152), (F - 6, W / 2 - 2, 274), "glass")
    x = R + 60
    while x < F - 260:                                                     # window pillars both sides
        for y0, y1 in ((-W / 2 - 1, -W / 2 + 4), (W / 2 - 4, W / 2 + 1)):
            p(f"Pillar{int(x)}_{int(y0)}", (x, y0, 152), (x + 9, y1, 274), "white")
        x += 115
    p("Roof", (R, -W / 2, 274), (F, W / 2, 300), "white")
    p("RoofPod", (R + 160, -W / 2 + 25, 300), (F - 260, W / 2 - 25, 332), "white")
    for y in (-W / 2 - 2, W / 2 + 2):                                    # a cyan light line along each flank
        p(f"Line{int(y)}", (R + 20, y - 1, 150), (F - 20, y + 1, 154), "cyan", shadows=False)
    p("Windscreen", (F - 1, -W / 2 + 8, 70), (F + 3, W / 2 - 8, 262), "glass")
    p("Visor", (F + 2, -W / 2 + 8, 250), (F + 5, W / 2 - 8, 290), "visor")
    p("HeadLED", (F + 2, -W / 2 + 14, 56), (F + 5, W / 2 - 14, 64), "head", shadows=False)
    p("Bumper", (F, -W / 2, 14), (F + 8, W / 2, 50), "teal")
    for y0, y1 in ((-W / 2 + 6, -W / 2 + 26), (W / 2 - 26, W / 2 - 6)):
        p(f"Tail{int(y0)}", (R - 4, y0, 50), (R, y1, 250), "tail", shadows=False)
    p("RearGlass", (R - 2, -W / 2 + 40, 170), (R + 2, W / 2 - 40, 262), "glass")
    for i, (x0, x1) in enumerate(((F - 170, F - 50), (-60, 60))):        # the doors, on the kerb side
        p(f"Door{i}", (x0, -W / 2 - 3, 16), (x1, -W / 2 + 1, 262), "glass")
        p(f"DoorSplit{i}", ((x0 + x1) / 2 - 2, -W / 2 - 4, 16), ((x0 + x1) / 2 + 2, -W / 2 - 2, 262), "white")
    for ax in axles:
        for y in (-W / 2 + 30, W / 2 - 30):
            part(f"{label}_Wheel{int(ax)}_{int(y)}", origin, yaw, (ax, y, wr), (wr * 2, wr * 2, 34), m("tyre"), folder, parent, mesh=CYL, roll=90)


def bus_pass(label, start, end, period, gap, phase=0.0, dwell=0.0, folder="Life"):
    """A bus that drives from start to end (ground points), stopping halfway for dwell seconds."""
    a = mover(label, start, end, period, gap, phase, folder, dwell=dwell)
    bus(label, start, a.get_actor_rotation().yaw, folder, parent=a)
    return a


# ---------------- the MRT train and the drone ----------------
def train(label, start, end, period=30.0, gap=25.0, phase=0.0, dwell=0.0, folder="Life", cars=4, nose=True):
    """An MRT train of `cars` 23 m cars on the rail head from start to end, its nose at start."""
    a = mover(label, start, end, period, gap, phase, folder, dwell=dwell)
    yaw = a.get_actor_rotation().yaw
    n = 2300 * cars
    if (car := lsw("mrt_car")) and (cab := lsw("mrt_cab")):   # tools/blender/transit.py; the rail head under its wheels
        for k in range(cars):
            fit(f"{label}_Car{k}", cab if nose and k == 0 else car, start, yaw, folder, a, along=(-1150 - 2300 * k, 0, 0))
        return a
    part(f"{label}_Body", start, yaw, (-n / 2, 0, 190), (n - 40, 320, 360), m("train"), folder, a)
    part(f"{label}_Windows", start, yaw, (-n / 2, 0, 245), (n - 120, 326, 90), m("trainwin"), folder, a, shadows=False)
    for k in range(1, 5):                                                   # the doors, both sides
        for y in (-163, 163):
            part(f"{label}_Door{k}_{y}", start, yaw, (-n / 2 + (k - 2.5) * n / 4.6, y, 160), (130, 4, 230), m("visor"), folder, a)
    if nose:
        part(f"{label}_Nose", start, yaw, (18, 0, 230), (8, 240, 12), m("head"), folder, a, shadows=False)
    for k in range(1, cars):                                                # the gaps between cars
        part(f"{label}_Gap{k}", start, yaw, (-k * 2300, 0, 190), (30, 330, 330), m("visor"), folder, a)
    return a


def drone(label, start, end, period=40.0, gap=30.0, phase=0.0, folder="Life"):
    """A delivery drone crossing the sky with its navigation lights."""
    body = lsw("drone")
    a = mover(label, start, end, period, gap, phase, folder, mesh=body or SPHERE)
    if body:                                                                # a delivery drone 1.6 m across, seen from below
        b = body.get_bounding_box()
        a.set_actor_scale3d(unreal.Vector(*[160 / max(b.max.x - b.min.x, b.max.y - b.min.y, 1.0)] * 3))
    else:
        a.get_component_by_class(unreal.StaticMeshComponent).set_material(0, m("steel"))
        a.set_actor_scale3d(unreal.Vector(2.2, 2.2, 0.7))
    yaw = a.get_actor_rotation().yaw
    for i, (dx, dy, mat) in enumerate(((120, 0, "navw"), (-120, 0, "navr"), (0, 120, "navr"), (0, -120, "navw"))):
        part(f"{label}_Nav{i}", start, yaw, (dx, dy, -5), (20, 20, 20), m(mat), folder, a, mesh=SPHERE, shadows=False)
    return a


# ---------------- the sky ----------------
def sky_material():
    """M_NightSky (any time of day, by its parameters): horizon-to-zenith gradient, drifting cloud, stars in the gaps."""
    path = f"{MAT_DIR}/M_NightSky"
    if eal.does_asset_exist(path):
        mat = unreal.load_asset(path)
        if any(str(p) == "Stars" for p in mel.get_scalar_parameter_names(mat)):
            if not mat.get_editor_property("is_sky"):  # the sky light's real-time capture sees only IsSky meshes
                mat.set_editor_property("is_sky", True)
                mel.recompile_material(mat)
                eal.save_asset(path, only_if_is_dirty=False)   # a Python edit leaves the package clean, so a plain save skipped it
            return mat
        eal.delete_asset(path)
    mat = tools.create_asset("M_NightSky", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("is_sky", True)  # the sky light's real-time capture sees only IsSky meshes

    def E(cls, x, y, **props):
        e = mel.create_material_expression(mat, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def C(a, b, ao="", bi=""):
        mel.connect_material_expressions(a, ao, b, bi)

    def tex(p, x, y):
        t = unreal.load_asset(p)
        st = unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if t.get_editor_property("srgb") else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
        cs = t.get_editor_property("compression_settings")
        if cs == unreal.TextureCompressionSettings.TC_MASKS:
            st = unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
        elif cs == unreal.TextureCompressionSettings.TC_GRAYSCALE:
            st = unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE if t.get_editor_property("srgb") else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE
        return E(unreal.MaterialExpressionTextureSample, x, y, texture=t, sampler_type=st)

    def P(name, x, y, v):
        return E(unreal.MaterialExpressionVectorParameter, x, y, parameter_name=name, default_value=unreal.LinearColor(*v, 1))

    def S(name, x, y, v):
        return E(unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=v)

    wp, cam = E(unreal.MaterialExpressionWorldPosition, -2000, 0), E(unreal.MaterialExpressionCameraPositionWS, -2000, 150)
    d = E(unreal.MaterialExpressionSubtract, -1800, 60); C(wp, d, "", "A"); C(cam, d, "", "B")
    n = E(unreal.MaterialExpressionNormalize, -1650, 60); C(d, n)
    z = E(unreal.MaterialExpressionComponentMask, -1500, 0, r=False, g=False, b=True, a=False); C(n, z)
    xy = E(unreal.MaterialExpressionComponentMask, -1500, 200, r=True, g=True, b=False, a=False); C(n, xy)
    h = E(unreal.MaterialExpressionSaturate, -1350, 0); C(z, h)
    hp = E(unreal.MaterialExpressionPower, -1200, 0, const_exponent=0.45); C(h, hp, "", "Base")
    grad = E(unreal.MaterialExpressionLinearInterpolate, -1000, -150)
    C(P("Horizon", -1200, -250, SKIES["night"][0]), grad, "", "A"); C(P("Zenith", -1200, -100, SKIES["night"][1]), grad, "", "B"); C(hp, grad, "", "Alpha")
    zb = E(unreal.MaterialExpressionAdd, -1350, 300, const_b=0.22); C(z, zb, "", "A")
    proj = E(unreal.MaterialExpressionDivide, -1200, 250); C(xy, proj, "", "A"); C(zb, proj, "", "B")
    sc = E(unreal.MaterialExpressionMultiply, -1050, 250, const_b=0.22); C(proj, sc, "", "A")
    drift = E(unreal.MaterialExpressionMultiply, -1050, 450)
    C(E(unreal.MaterialExpressionTime, -1200, 450), drift, "", "A"); C(E(unreal.MaterialExpressionConstant2Vector, -1200, 550, r=0.004, g=0.0016), drift, "", "B")
    uv = E(unreal.MaterialExpressionAdd, -900, 300); C(sc, uv, "", "A"); C(drift, uv, "", "B")
    cl = tex("/Engine/EngineSky/T_Sky_Clouds_M", -750, 300); C(uv, cl, "", "UVs")
    cm = E(unreal.MaterialExpressionMultiply, -550, 300); C(cl, cm, "R", "A"); C(S("Cloudiness", -700, 450, 1.4), cm, "", "B")
    fade = E(unreal.MaterialExpressionMultiply, -1200, 120, const_b=5.0); C(h, fade, "", "A")   # no cloud smeared along the horizon
    fades = E(unreal.MaterialExpressionSaturate, -1050, 120); C(fade, fades)
    cmask0 = E(unreal.MaterialExpressionMultiply, -400, 250); C(cm, cmask0, "", "A"); C(fades, cmask0, "", "B")
    cmask = E(unreal.MaterialExpressionSaturate, -250, 250); C(cmask0, cmask)
    sky = E(unreal.MaterialExpressionLinearInterpolate, -100, 0)
    C(grad, sky, "", "A"); C(P("CloudGlow", -400, 80, SKIES["night"][2]), sky, "", "B"); C(cmask, sky, "", "Alpha")
    suv = E(unreal.MaterialExpressionMultiply, -900, 650, const_b=6.0); C(proj, suv, "", "A")
    st = tex("/Engine/EngineSky/T_Sky_Stars", -750, 650); C(suv, st, "", "UVs")
    gaps = E(unreal.MaterialExpressionOneMinus, -100, 400); C(cmask, gaps)
    s1 = E(unreal.MaterialExpressionMultiply, -550, 650); C(st, s1, "R", "A"); C(S("Stars", -700, 750, 0.35), s1, "", "B")
    s2 = E(unreal.MaterialExpressionMultiply, 50, 500); C(s1, s2, "", "A"); C(gaps, s2, "", "B")
    s3 = E(unreal.MaterialExpressionMultiply, 200, 500); C(s2, s3, "", "A"); C(h, s3, "", "B")
    total = E(unreal.MaterialExpressionAdd, 250, 0); C(sky, total, "", "A"); C(s3, total, "", "B")
    out = E(unreal.MaterialExpressionMultiply, 450, 0); C(total, out, "", "A"); C(S("Brightness", 250, 200, 1.0), out, "", "B")
    mel.connect_material_property(out, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    eal.save_asset(path)
    return mat


def sky(mode, centre, folder, brightness=None, moon_dir=(0.70, -0.42, 0.58), skylight=None):
    """The sky over a set: the dome, the moon (night), a sky light, and any height fog kept off the dome. brightness
    scales the dome for a map whose exposure differs. Returns the dome."""
    horizon, zenith, cloud, bright, stars, _, has_moon = SKIES[mode]
    mi = instance(f"MI_Sky_{mode.title()}", sky_material(), {"Horizon": (*horizon, 1), "Zenith": (*zenith, 1), "CloudGlow": (*cloud, 1)},
                  {"Brightness": brightness or bright, "Stars": stars, "Cloudiness": 1.4 if mode == "night" else 1.1})
    mesh = unreal.load_asset("/Engine/EngineSky/SM_SkySphere")
    bb = mesh.get_bounding_box()
    dome = actors.spawn_actor_from_class(unreal.StaticMeshActor, centre, unreal.Rotator())
    sm = dome.static_mesh_component
    sm.set_static_mesh(mesh)
    sm.set_material(0, mi)
    sm.set_editor_property("cast_shadow", False)
    sm.set_collision_profile_name("NoCollision")
    dome.set_actor_scale3d(unreal.Vector(1, 1, 1) * (SKY_RADIUS / max((bb.max.x - bb.min.x) / 2, 1)))
    place(dome, "SkyDome", folder)
    if has_moon:
        d = unreal.Vector(*moon_dir)
        d = d * (1.0 / math.sqrt(d.x ** 2 + d.y ** 2 + d.z ** 2))
        at = centre + d * (SKY_RADIUS * 0.87)
        mo = actors.spawn_actor_from_class(unreal.StaticMeshActor, at, unreal.Rotator())
        mo.static_mesh_component.set_static_mesh(SPHERE)
        mo.static_mesh_component.set_material(0, m("moon"))
        mo.static_mesh_component.set_editor_property("cast_shadow", False)
        mo.static_mesh_component.set_collision_profile_name("NoCollision")
        mo.set_actor_scale3d(unreal.Vector(18, 18, 18))
        place(mo, "Moon", folder)
    sl = actors.spawn_actor_from_class(unreal.SkyLight, centre + unreal.Vector(0, 0, 600), unreal.Rotator())
    c = sl.get_component_by_class(unreal.SkyLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    # captured once at load, not in real time: a real-time capture sees the dome only while it is on screen, so indoors
    # (the dome occlusion-culled behind the walls) the sky light went black, and it popped as a window came into view
    c.set_editor_property("real_time_capture", False)
    c.set_editor_property("sky_distance_threshold", SKY_RADIUS * 0.5)   # only the dome counts as sky, not the estate
    c.set_editor_property("intensity", skylight if skylight is not None else SKIES[mode][5])
    place(sl, "SkyGlow", folder)
    for f in actors.get_all_level_actors():
        if isinstance(f, unreal.ExponentialHeightFog):
            f.get_component_by_class(unreal.ExponentialHeightFogComponent).set_editor_property("fog_cutoff_distance", SKY_RADIUS * 0.75)
    return dome


# ---------------- the city around a set ----------------
TREE = "/Game/PolyHaven/Models/jacaranda_tree/jacaranda_tree/StaticMeshes/jacaranda_tree"
SHRUBS = ("/Game/PolyHaven/Models/shrub_02/shrub_02/StaticMeshes/shrub_02_a", "/Game/PolyHaven/Models/shrub_04/shrub_04/StaticMeshes/shrub_04")


def box(label, lo, hi, mat, folder, mesh=None, shadows=True):
    """A static box (or mesh) filling lo..hi, no collision (the city is beyond reach)."""
    c = unreal.Vector(*((a + b) / 2 for a, b in zip(lo, hi)))
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, c, unreal.Rotator())
    sm = a.static_mesh_component
    sm.set_static_mesh(mesh or CUBE)
    sm.set_material(0, mat)
    sm.set_collision_profile_name("NoCollision")
    if not shadows:
        sm.set_editor_property("cast_shadow", False)
    a.set_actor_scale3d(unreal.Vector(*(abs(b - a) * 0.01 for a, b in zip(lo, hi))))
    return place(a, label, folder)


def model(label, path, x, y, folder, z=0.0, height=None, yaw=0.0):
    """A mesh standing on z at x, y, scaled uniformly to `height` cm."""
    mesh = unreal.load_asset(path)
    b = mesh.get_bounding_box()
    s = height / max(b.max.z - b.min.z, 1e-3) if height else 1.0
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z - b.min.z * s), unreal.Rotator(yaw=yaw))
    a.static_mesh_component.set_static_mesh(mesh)
    a.static_mesh_component.set_collision_profile_name("NoCollision")
    a.set_actor_scale3d(unreal.Vector(s, s, s))
    return place(a, label, folder)


def lamp_post(label, at, toward, folder, lit):
    """An LED street lamp at `at` (x, y) with its arm reaching `toward` (a unit x, y); lit: a real light under it."""
    x, y = at
    tx, ty = toward
    if post := lsw("street_lamp"):        # tools/blender/street.py: the pole 30 cm in from its back, the head 1 m out
        fit(f"{label}_Post", post, unreal.Vector(x, y, 0), math.degrees(math.atan2(ty, tx)), folder, along=(50, 0, 0))
        hx, hy = x + tx * 97, y + ty * 97
    else:
        box(f"{label}_Pole", (x - 8, y - 8, 0), (x + 8, y + 8, 880), m("steel"), folder, mesh=CYL)
        hx, hy = x + tx * 160, y + ty * 160
        box(f"{label}_Arm", (min(x, hx) - 5, min(y, hy) - 5, 862), (max(x, hx) + 5, max(y, hy) + 5, 872), m("steel"), folder)
        box(f"{label}_Head", (hx - 40, hy - 40, 850), (hx + 40, hy + 40, 866), m("steel"), folder)
        box(f"{label}_LED", (hx - 34, hy - 34, 846), (hx + 34, hy + 34, 850), surf("MI_City_LED", (0, 0, 0), 0.5, glow=(14, 13, 11)), folder, shadows=False)
    if lit:
        a = actors.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(hx, hy, 840), unreal.Rotator(pitch=-90, yaw=0, roll=0))
        c = a.get_component_by_class(unreal.LightComponent)
        for k, v in (("intensity", 9000.0), ("use_temperature", True), ("temperature", 4000.0), ("attenuation_radius", 2600.0),
                     ("outer_cone_angle", 62.0), ("cast_shadows", False)):
            c.set_editor_property(k, v)
        place(a, f"{label}_Light", folder)


def city(bounds, mode, folder, mat, haze=1.0, faces="", walkers=(), seed="city", moon_dir=(-0.63, -0.53, 0.57)):
    """The living city around a set whose rooms and grounds fill bounds (x0, y0, x1, y1): the sky; two roads with
    traffic both ways (keep left), lamp posts and trees on the pavements, a bus; an MRT viaduct with its trains
    beyond one road; park connectors with joggers on the other two sides; a delivery drone by night.
    faces: the sides ("NSEW") the set's windows and open grounds look out on, which get the roads and the people.
    walkers: MetaHuman classes for the people on the pavements and paths (a handful: each is a full MetaHuman).
    mat(name): the kit's materials ("asphalt", "concrete")."""
    import random
    rng = random.Random(seed)
    X0, Y0, X1, Y1 = bounds
    night = mode == "night"
    sky(mode, unreal.Vector((X0 + X1) / 2, (Y0 + Y1) / 2, 0), folder, brightness=haze * (0.4 if night else 1.1), moon_dir=moon_dir,
        skylight=6.0 if night else 1.2)   # a city night: low cloud lit orange from below, never black
    kerb, lane = surf("MI_City_Kerb", (0.36, 0.36, 0.35), 0.9), surf("MI_City_Lane", (0.7, 0.7, 0.66), 0.6)
    grass = mat("g_grass")   # Poly Haven leafy_grass (a flat green surf read as a blue wall at a low angle)
    nsw = sum(f in "NS" for f in faces) >= sum(f in "EW" for f in faces)
    roads, parks = ("NS", "EW") if nsw else ("EW", "NS")
    M, EXT = 1500.0, 9000.0
    people = list(walkers)

    def frame(side):
        """(along-axis lo, hi), out(d): the perpendicular coordinate d out from the set, and the outward sign."""
        if side in "NS":
            lo, hi, base, sign = X0 - EXT, X1 + EXT, (Y1 if side == "N" else Y0), (1 if side == "N" else -1)
        else:
            lo, hi, base, sign = Y0 - EXT, Y1 + EXT, (X1 if side == "E" else X0), (1 if side == "E" else -1)
        return lo, hi, (lambda d: base + sign * d), sign

    def strip(label, side, d0, d1, z0, z1, material, a0=None, a1=None, **kw):
        lo, hi, out, _ = frame(side)
        a0, a1 = lo if a0 is None else a0, hi if a1 is None else a1
        p, q = sorted((out(d0), out(d1)))
        if side in "NS":
            return box(label, (a0, p, z0), (a1, q, z1), material, folder, **kw)
        return box(label, (p, a0, z0), (q, a1, z1), material, folder, **kw)

    def xy(side, a, d):
        _, _, out, _ = frame(side)
        return (a, out(d)) if side in "NS" else (out(d), a)

    def vec(side, a, d, z=0.0):
        x, y = xy(side, a, d)
        return unreal.Vector(x, y, z)

    for side in roads:
        lo, hi, out, sign = frame(side)
        span = (X0, X1) if side in "NS" else (Y0, Y1)
        near = side in faces
        strip(f"City{side}_Lawn", side, 0, M, -2, -0.5, grass)          # the estate lawn up to the pavement (a window looked down on the void)
        strip(f"City{side}_PaveNear", side, M, M + 350, 0, 15, mat("concrete"))
        strip(f"City{side}_KerbNear", side, M + 335, M + 350, 0, 16, kerb)
        strip(f"City{side}_Road", side, M + 350, M + 1100, -5, 1, mat("asphalt"))
        a = lo
        while a < hi:                                                     # the lane dashes
            strip(f"City{side}_Dash{int(a)}", side, M + 718, M + 732, 0, 1.6, lane, a, a + 300, shadows=False)
            a += 900
        strip(f"City{side}_PaveFar", side, M + 1100, M + 1450, 0, 15, mat("concrete"))
        strip(f"City{side}_Verge", side, M + 1450, M + 3600, -2, 3, grass)
        n = 0
        a = lo + rng.uniform(0, 1200)
        while a < hi:                                                     # lamps on the near pavement, trees between
            lit = night and span[0] - 3000 < a < span[1] + 3000 and n < 6
            n += lit
            lamp_post(f"City{side}_Lamp{int(a)}", xy(side, a, M + 300), (0, sign) if side in "NS" else (sign, 0), folder, lit)
            for t in (a + 1500 + rng.uniform(-200, 200),):
                model(f"City{side}_Tree{int(t)}", TREE, *xy(side, t, M + 170), folder, height=rng.uniform(800, 1200), yaw=rng.uniform(0, 360))
            a += 3000
        a = lo + rng.uniform(0, 900)
        while a < hi:                                                     # the verge beyond: a row of trees, shrubs
            model(f"City{side}_Verge{int(a)}", TREE, *xy(side, a, M + rng.uniform(1700, 2300)), folder, height=rng.uniform(900, 1400), yaw=rng.uniform(0, 360))
            if rng.random() < 0.5:
                model(f"City{side}_Shrub{int(a)}", rng.choice(SHRUBS), *xy(side, a + 400, M + 1600), folder, height=rng.uniform(90, 160), yaw=rng.uniform(0, 360))
            a += rng.uniform(1100, 1900)
        # traffic: keep left. Along +X the left is -Y; along +Y it is +X. So on a road N of the set (sign +1) the
        # near lane runs +X; on an E road (sign +1) the near lane runs -Y.
        for d, k in ((M + 537, 0), (M + 912, 1)):
            fwd = (1 if (k == 0) == (sign > 0) else -1) if side in "NS" else (1 if (k == 0) == (sign < 0) else -1)
            a0, a1 = (lo, hi) if fwd > 0 else (hi, lo)
            length = hi - lo
            period = length / rng.uniform(1200, 1600)
            for c in range(4):                    # steady traffic: four cars spread along the lane, already under way
                car(f"City{side}_Car{k}{c}", vec(side, a0, d), vec(side, a1, d), period, gap=rng.uniform(1, 6),
                    phase=-(c * period / 4 + rng.uniform(0, 3)), folder=folder, beam=night and c % 2 == 0, paint=(c + k + len(side)) % len(PAINTS))
            if k == 0 and near:
                bus_pass(f"City{side}_Bus", vec(side, a0, d), vec(side, a1, d), length / 1000, gap=rng.uniform(30, 50),
                         phase=rng.uniform(5, 30), folder=folder)
        if near and people:                                               # someone walking the near pavement
            who = people.pop(0)
            p0, p1 = xy(side, (X0 + X1) / 2 - 3000 if side in "NS" else (Y0 + Y1) / 2 - 3000, M + 120), \
                xy(side, (X0 + X1) / 2 + 3000 if side in "NS" else (Y0 + Y1) / 2 + 3000, M + 120)
            w = actors.spawn_actor_from_class(unreal.AmbientWalker, unreal.Vector(p0[0], p0[1], 15), unreal.Rotator())
            w.set_editor_property("points", [unreal.Vector(p0[0], p0[1], 15), unreal.Vector(p1[0], p1[1], 15)])
            w.set_editor_property("speed", rng.uniform(85, 115))
            w.set_editor_property("pause", rng.uniform(1, 4))
            w.set_editor_property("meta_human_class", who)
            place(w, f"City{side}_Walker", folder)
    # the MRT viaduct beyond the first road, and its trains both ways
    side = roads[0]
    lo, hi, out, sign = frame(side)
    d = M + 3000
    strip("MRT_Deck", side, d - 450, d + 450, 900, 1000, mat("concrete"))
    strip("MRT_Parapet0", side, d - 450, d - 430, 1000, 1110, mat("concrete"))
    strip("MRT_Parapet1", side, d + 430, d + 450, 1000, 1110, mat("concrete"))
    a = lo + 1200
    while a < hi:
        x, y = xy(side, a, d)
        box(f"MRT_Pier{int(a)}", (x - 90, y - 90, 0), (x + 90, y + 90, 900), mat("concrete"), folder, mesh=CYL)
        a += 2600
    for k, (dd, fwd) in enumerate(((d - 210, 1), (d + 210, -1))):
        a0, a1 = (lo - 6000, hi + 6000) if fwd > 0 else (hi + 6000, lo - 6000)
        train(f"MRT_Train{k}", vec(side, a0, dd, 1000), vec(side, a1, dd, 1000), period=(hi - lo + 12000) / 1800,
              gap=rng.uniform(20, 35), phase=rng.uniform(0, 20) + k * 15, folder=folder)
    # park connectors on the other two sides: a footpath through grass and trees, someone jogging
    for side in parks:
        lo, hi, out, sign = frame(side)
        span = (X0, X1) if side in "NS" else (Y0, Y1)
        strip(f"Park{side}_Grass", side, 0, M + 3600, -2, -0.5, grass)
        strip(f"Park{side}_Path", side, M + 500, M + 750, 0, 5, mat("concrete"))
        a = lo + rng.uniform(0, 800)
        while a < hi:
            model(f"Park{side}_Tree{int(a)}", TREE, *xy(side, a, M + rng.choice((rng.uniform(100, 400), rng.uniform(900, 3200)))), folder,
                  height=rng.uniform(800, 1400), yaw=rng.uniform(0, 360))
            a += rng.uniform(700, 1400)
        if night:
            a = lo + 1000
            n = 0
            while a < hi:
                lit = span[0] - 2000 < a < span[1] + 2000 and n < 3
                n += lit
                lamp_post(f"Park{side}_Lamp{int(a)}", xy(side, a, M + 460), (0, 0), folder, lit)
                a += 3500
        if people and side in faces:
            who = people.pop(0)
            c = (X0 + X1) / 2 if side in "NS" else (Y0 + Y1) / 2
            p0, p1 = xy(side, c - 4000, M + 625), xy(side, c + 4000, M + 625)
            w = actors.spawn_actor_from_class(unreal.AmbientWalker, unreal.Vector(p0[0], p0[1], 5), unreal.Rotator())
            w.set_editor_property("points", [unreal.Vector(p0[0], p0[1], 5), unreal.Vector(p1[0], p1[1], 5)])
            w.set_editor_property("speed", 190.0)                         # a jogger
            w.set_editor_property("pause", 6.0)
            w.set_editor_property("meta_human_class", who)
            place(w, f"Park{side}_Jogger", folder)
    if night:
        cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
        drone("Drone", unreal.Vector(cx - 30000, cy + 4000, 2600), unreal.Vector(cx + 30000, cy - 2000, 2200), period=45, gap=25, phase=8, folder=folder)
