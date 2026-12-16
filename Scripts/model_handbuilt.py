"""Put real models in place of the engine-shape furniture of the four hand-built maps (build_evening.py, build_bathroom.py,
build_nightdesk.py, build_mvp.py). Each listed box keeps its actor, label and every pointer a director holds to it, but
its mesh becomes the model, stretched to fill the box (or the union of the box and its listed parts, which are hidden;
a counter is cut into cabinet modules). Re-runnable: the first run tags each box with its original transform and
material. Run after those builders, before dress_handbuilt.py.
    Scripts/ue.sh py Scripts/model_handbuilt.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal  # noqa: E402
from sets_a import MODELS  # noqa: E402
from sets_common import FAB_MUG  # noqa: E402

sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
YAW = {"N": 0, "W": 90, "S": 180, "E": 270}   # turns a model's front (+Y) to face this way


def meshes(kind):
    """The StaticMesh parts of lsw_<kind>, a MODELS entry, or a mesh path; [] while not imported."""
    path = MODELS[kind][0] if kind in MODELS else kind if kind.startswith("/") else f"/Game/Custom/Models/lsw_{kind}/"
    if not path.endswith("/"):
        m = unreal.load_asset(path)
        return [m] if isinstance(m, unreal.StaticMesh) else []
    reg.scan_paths_synchronous([path.rstrip("/")], True)
    return [unreal.load_asset(str(d.package_name)) for d in reg.get_assets_by_path(path.rstrip("/"), recursive=True)
            if str(d.asset_class_path.asset_name) == "StaticMesh"]


def shape(a):
    """(component, original world transform, original material path) of a box actor: from its tags once swapped."""
    c = next((c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh), None)
    tags = {str(t).split(":", 1)[0]: str(t).split(":", 1)[1] for t in a.tags if ":" in str(t)}
    if "lswbox" in tags:
        v = [float(x) for x in tags["lswbox"].split(",")]
        t = unreal.Transform(unreal.Vector(*v[0:3]), unreal.Rotator(roll=v[3], pitch=v[4], yaw=v[5]), unreal.Vector(*v[6:9]))
        return c, t, tags.get("lswmat", "")
    t = c.get_world_transform()
    mat = c.get_material(0)
    l, r, s = t.translation, t.rotation.rotator(), t.scale3d
    a.tags = list(a.tags) + [unreal.Name(f"lswbox:{l.x},{l.y},{l.z},{r.roll},{r.pitch},{r.yaw},{s.x},{s.y},{s.z}"),
                             unreal.Name(f"lswmat:{mat.get_path_name() if mat else ''}")]
    return c, t, mat.get_path_name() if mat else ""


def fitted(ms, t, face, grow=False, uniform=False, natural=False):
    """World transform putting the model (parts ms) in the box t (an engine shape: 100 cm, centred), front to `face` in the
    box's own frame, standing on the box's floor. grow: the box's thinnest side takes the model's own depth (a door in
    a 4 cm slab); uniform: kept in proportion, as large as fits."""
    bbs = [m.get_bounding_box() for m in ms]
    mn = [min(getattr(b.min, k) for b in bbs) for k in "xyz"]
    mx = [max(getattr(b.max, k) for b in bbs) for k in "xyz"]
    ext = [max(b - a, 1e-3) for a, b in zip(mn, mx)]
    yaw = YAW[face]
    turned = round(yaw / 90) % 2
    box = [t.scale3d.x * 100, t.scale3d.y * 100, t.scale3d.z * 100]
    own = [ext[1], ext[0], ext[2]] if turned else ext           # the model's extents along the box's axes
    k = [box[i] / own[i] for i in range(3)]
    if grow:
        i = min(range(2), key=lambda i: box[i])
        k[i] = 1.0
        box[i] = own[i]
    if uniform:
        k = [min(k)] * 3
    if natural:                                                 # its own size, centred in the box, on its floor
        k = [1.0] * 3
    s = [k[1], k[0], k[2]] if turned else k                     # per model axis
    rot = t.rotation.rotator()
    turn = unreal.MathLibrary.compose_rotators(unreal.Rotator(yaw=yaw), rot)
    # the model's footprint middle and its floor go to the box's middle and floor
    mid = unreal.Vector((mn[0] + mx[0]) / 2 * s[0], (mn[1] + mx[1]) / 2 * s[1], mn[2] * s[2])
    off = unreal.MathLibrary.greater_greater_vector_rotator(mid, turn)            # rotate mid by turn
    floor = unreal.MathLibrary.greater_greater_vector_rotator(unreal.Vector(0, 0, -t.scale3d.z * 50), rot)
    return unreal.Transform(t.translation + floor - off, turn, unreal.Vector(*s))


def swap(by, label, kind, face, parts=(), slots=None, module=None, grow=False, uniform=False, natural=False, on=None, top=None):
    """Make the box `label` (with `parts` hidden into it) the model `kind`. slots: {slot: label whose box colour it takes};
    on / top: the heights it spans instead of the box's (a screen box floating over its desk; a booth kept at its own height)."""
    if label not in by:
        unreal.log_warning(f"model_handbuilt: no {label}")
        return
    ms = meshes(kind)
    if not ms:
        unreal.log_warning(f"model_handbuilt: {kind} not imported; {label} stays a box")
        return
    a = by[label]
    c, t, _ = shape(a)
    mats = {n: shape(by[n])[2] for n in {label, *parts} if n in by}
    if parts:                                                    # the union of the box and its parts, unturned
        lo, hi = [1e9] * 3, [-1e9] * 3
        for n in (label, *parts):
            if n not in by:
                continue
            _, pt, _ = shape(by[n])
            for i, (p, h) in enumerate(zip((pt.translation.x, pt.translation.y, pt.translation.z),
                                           (pt.scale3d.x * 50, pt.scale3d.y * 50, pt.scale3d.z * 50))):
                lo[i], hi[i] = min(lo[i], p - h), max(hi[i], p + h)
            if n != label:
                for pc in by[n].get_components_by_class(unreal.StaticMeshComponent):
                    pc.set_visibility(False)
                    pc.set_hidden_in_game(True)
                    pc.set_collision_profile_name("NoCollision")
        t = unreal.Transform(unreal.Vector(*[(l + h) / 2 for l, h in zip(lo, hi)]), unreal.Rotator(),
                             unreal.Vector(*[(h - l) / 100 for l, h in zip(lo, hi)]))
    if on is not None or top is not None:
        z0 = t.translation.z - t.scale3d.z * 50 if on is None else on
        z1 = t.translation.z + t.scale3d.z * 50 if top is None else top
        t = unreal.Transform(unreal.Vector(t.translation.x, t.translation.y, (z0 + z1) / 2), t.rotation.rotator(),
                             unreal.Vector(t.scale3d.x, t.scale3d.y, (z1 - z0) / 100))
    for old in [x for x in sub.get_all_level_actors() if x.get_actor_label().startswith((f"{label}_Mod", f"{label}_Part"))]:
        sub.destroy_actor(old)
    boxes = [t]
    if module:                                                   # cabinets side by side along the long side
        long = 0 if t.scale3d.x >= t.scale3d.y else 1
        L = (t.scale3d.x, t.scale3d.y)[long] * 100
        n = max(1, round(L / module))
        boxes = []
        for i in range(n):
            loc, sc = t.translation, t.scale3d
            d = (i + 0.5) * L / n - L / 2
            boxes.append(unreal.Transform(unreal.Vector(loc.x + (d if long == 0 else 0), loc.y + (d if long else 0), loc.z),
                                          t.rotation.rotator(), unreal.Vector(sc.x / n if long == 0 else sc.x, sc.y / n if long else sc.y, sc.z)))
    tint = {slot: unreal.load_asset(mats[src]) for slot, src in (slots or {}).items() if mats.get(src)}
    for i, bt in enumerate(boxes):
        ft = fitted(ms, bt, face, grow, uniform, natural)
        for j, m in enumerate(ms):
            if i == 0 and j == 0:
                comp = c
            else:                                                # the other modules and parts: their own actors
                x = sub.spawn_actor_from_class(unreal.StaticMeshActor, ft.translation, ft.rotation.rotator())
                x.set_actor_label(f"{label}_Mod{i}" if j == 0 else f"{label}_Part{i}_{j}")
                x.set_folder_path(a.get_folder_path())
                comp = x.static_mesh_component
                if a.root_component.mobility == unreal.ComponentMobility.MOVABLE:
                    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
                    x.attach_to_actor(a, "", *[unreal.AttachmentRule.KEEP_WORLD] * 3, False)
            comp.set_static_mesh(m)
            for k in range(comp.get_num_materials()):
                comp.set_material(k, None)                       # the model's own materials...
            for k, sl in enumerate(m.static_materials):
                if str(sl.material_slot_name) in tint:           # ...but the room's colour where asked
                    comp.set_material(k, tint[str(sl.material_slot_name)])
            comp.set_world_transform(ft, False, True)
    unreal.log(f"model_handbuilt: {label} -> {kind} x{len(boxes)}")
    return a


def open_map(path):
    unreal.EditorLoadingAndSavingUtils.load_map(path)
    return {x.get_actor_label(): x for x in sub.get_all_level_actors()}


def save(path):
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"model_handbuilt: saved {path}")


# ---------------- Prologue: the flat, the bathroom, the bag she gives away ----------------
by = open_map("/Game/Maps/Prologue")
director = next((x for x in sub.get_all_level_actors() if x.get_class().get_name() == "EveningDirector"), None)
swap(by, "Counter", "base_unit", "S", parts=["Counter_Kick", "Counter_DrawerLine", *[f"Counter_{k}{i}" for k in ("Gap", "Handle") for i in range(6)]],
     slots={"Body": "Counter", "Plinth": "Counter_Kick"}, module=60)
swap(by, "Worktop", "worktop", "S", slots={"Top": "Worktop"})
swap(by, "WallCupboards", "wall_unit", "S", parts=["WallCupboards_Under", *[f"WallCupboard_{k}{i}" for k in ("Gap", "Handle") for i in range(5)]],
     slots={"Body": "WallCupboards"}, module=68)
swap(by, "Sofa_Base", "sofa_modern", "E", parts=["Sofa_Feet", "Sofa_Seat1", "Sofa_Seat2", "Sofa_Back", "Sofa_ArmS", "Sofa_ArmN"])
swap(by, "Sofa_Cushion", "/Game/PolyHaven/Models/throw_pillows_01/throw_pillows_01/StaticMeshes/throw_pillows_01_pillow01", "E")
swap(by, "CatBed", "cat_bed", "E", parts=["CatBed_Rim"])
swap(by, "FoodBag", "paper_bag", "S")
swap(by, "FrontDoor", "door", "W", grow=True)
swap(by, "Bath_Base", "bath", "E", parts=["Bath_Back", "Bath_Front", "Bath_End_A", "Bath_End_B", "Bath_Panel"])
swap(by, "BathTaps", "tap", "N", natural=True, on=45)   # a deck mixer on the rim, spout into the bath
swap(by, "Sink_Basin", "basin", "W", parts=["Sink_Pedestal", "Sink_Tap"])
swap(by, "Mirror_Frame", "mirror_frame", "W")
swap(by, "MirrorStrip_Fitting", "batten", "W")
swap(by, "TowelRail", "towel_rail", "S")
swap(by, "Towel", "towel_hung", "S", slots={"Cloth": "Towel"})
cat = next((x for x in sub.get_all_level_actors() if x.get_class().get_name() == "AmbientCat"), None)
if cat and (ms := meshes("cat")):                  # the modelled cat in place of its shapes (AAmbientCat::Model), facing +X
    b = ms[0].get_bounding_box()
    cat.get_editor_property("model").set_static_mesh(ms[0])
    cat.get_editor_property("model").set_relative_location_and_rotation(
        unreal.Vector(-(b.min.y + b.max.y) / 2, (b.min.x + b.max.x) / 2, -b.min.z), unreal.Rotator(yaw=-90), False, True)
if swap(by, "Door", "door", "S", grow=True) and director:   # the model has its own handle
    dc = director.get_editor_property("door_closed")
    if dc.scale3d.y < 0.5:        # still build_evening's 4 cm cube slab: its closed place, fitted the same way
        director.set_editor_property("door_closed", fitted(meshes("door"), dc, "S", grow=True))
save("/Game/Maps/Prologue")

# ---------------- NightDesk: the booths, the key room, the pantry ----------------
by = open_map("/Game/Maps/NightDesk")
for n in (12, 13, 14):
    swap(by, f"Booth{n}_Desk", "booth", "S", parts=[f"Booth{n}_Partition_L", f"Booth{n}_Partition_R"],
         slots={"Fabric": f"Booth{n}_Partition_L", "Top": f"Booth{n}_Desk"}, top=165)   # its desk stays at 72 cm
    swap(by, f"Booth{n}_Screen", "monitor", "S", slots={"Screen": f"Booth{n}_Screen"}, natural=True, on=72)
swap(by, "KeyRoom_Door", "door", "W", grow=True)
swap(by, "KeyRoom_Reader", "card_reader", "W", uniform=True)
swap(by, "Pantry_Counter", "base_unit", "S", slots={"Body": "Pantry_Counter"}, module=60)
swap(by, "Pantry_Worktop", "worktop", "S", slots={"Top": "Pantry_Worktop"})
swap(by, "Coffee", FAB_MUG, "S", uniform=True)
swap(by, "TehTarik_1", "tea_glass", "S", uniform=True)
save("/Game/Maps/NightDesk")

# ---------------- Floor0814: Vance's console ----------------
by = open_map("/Game/Maps/Floor0814")
swap(by, "Console_Desk", "office_desk", "S", parts=["Console_Leg"])
for s in ("L", "R"):
    swap(by, f"Console_Screen_{s}", "monitor", "S", slots={"Screen": f"Console_Screen_{s}"}, natural=True, on=76)
save("/Game/Maps/Floor0814")

# ---------------- Kitchen0740: Rhea's kitchen ----------------
by = open_map("/Game/Maps/Kitchen0740")
swap(by, "Counter", "base_unit", "S", slots={"Body": "Counter"}, module=60)
swap(by, "Worktop", "worktop", "S", slots={"Top": "Worktop"})
swap(by, "Kettle", "old_kettle", "S", uniform=True)
swap(by, "Table", "table", "N", parts=["Table_Leg"], slots={"Top": "Table"})
for n in ("MayasMug", "SecondMug"):
    swap(by, n, FAB_MUG, "S", uniform=True)
save("/Game/Maps/Kitchen0740")
