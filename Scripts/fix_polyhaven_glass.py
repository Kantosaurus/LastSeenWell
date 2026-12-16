"""Run after Scripts/import_polyhaven.py: Interchange imports glTF glass (picture frames, cabinet doors, kettle window,
tube covers) as opaque materials, which render as dark sheets over what is behind them. Every *_glass slot except the
wall clock's (which came in translucent and renders fine) gets M_NoGlass, a masked material that draws nothing. The
pictures' own *_artwork materials also shade dark (the grey roughness map lands in metallic), so each picture gets
MI_<model>_Picture of M_Picture: its photo as base colour, metallic 0, roughness 0.7. Leaves and other cut-outs (a base
colour texture with "alpha" in its name) come in translucent, which Nanite draws as solid cards and which sorts badly: they move to the glTF
masked, two-sided parent.
Scripts/ue.sh py Scripts/fix_polyhaven_glass.py"""
import glob
import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
NO_GLASS = "/Game/PolyHaven/M_NoGlass"
if not unreal.EditorAssetLibrary.does_asset_exist(NO_GLASS):
    mel = unreal.MaterialEditingLibrary
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_NoGlass", "/Game/PolyHaven", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    zero = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0)
    zero.set_editor_property("r", 0.0)
    mel.connect_material_property(zero, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
GLASS = unreal.load_asset(NO_GLASS)
PICTURE = "/Game/PolyHaven/M_Picture"
mel = unreal.MaterialEditingLibrary
if not unreal.EditorAssetLibrary.does_asset_exist(PICTURE):
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_Picture", "/Game/PolyHaven", unreal.Material, unreal.MaterialFactoryNew())
    tex = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -400, 0)
    tex.set_editor_property("parameter_name", "Photo")
    mel.connect_material_property(tex, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    for prop, v, y in ((unreal.MaterialProperty.MP_METALLIC, 0.0, 200), (unreal.MaterialProperty.MP_ROUGHNESS, 0.7, 300)):
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, y)
        c.set_editor_property("r", v)
        mel.connect_material_property(c, "", prop)
    m.set_editor_property("two_sided", True)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
PIC = unreal.load_asset(PICTURE)
CUTOUT = unreal.load_asset("/Game/PolyHaven/Parents/MI_Default_Mask_DS"  # the Nanite-flagged copy (nanite_polyhaven.py)
                           if unreal.EditorAssetLibrary.does_asset_exist("/Game/PolyHaven/Parents/MI_Default_Mask_DS")
                           else "/InterchangeAssets/gltf/MaterialInstances/MI_Default_Mask_DS")
if not mel.get_material_property_input_node(PIC, unreal.MaterialProperty.MP_EMISSIVE_COLOR):  # a picture holds its own in a dim room
    lit = mel.create_material_expression(PIC, unreal.MaterialExpressionMultiply, -150, 100)
    lit.set_editor_property("const_b", 0.35)
    mel.connect_material_expressions(mel.get_material_property_input_node(PIC, unreal.MaterialProperty.MP_BASE_COLOR), "RGB", lit, "A")
    mel.connect_material_property(lit, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(PIC)
    unreal.EditorAssetLibrary.save_loaded_asset(PIC)


def picture(art):
    """An M_Picture instance showing the photo of the glTF artwork material `art`, made once next to it."""
    photo = next((t.parameter_value for t in art.get_editor_property("texture_parameter_values")
                  if str(t.parameter_info.name) == "BaseColorTexture"), None)
    if photo is None:
        return None
    folder, name = art.get_path_name().rsplit("/", 1)[0], "MI_" + art.get_name() + "_Picture"
    if unreal.EditorAssetLibrary.does_asset_exist(f"{folder}/{name}"):
        return unreal.load_asset(f"{folder}/{name}")
    mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, PIC)
    mel.set_material_instance_texture_parameter_value(mi, "Photo", photo)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi


for f in sorted(glob.glob(ROOT + "PolyHaven/Models/*/*/StaticMeshes/*.uasset")):
    path = "/Game/" + f[len(ROOT):-len(".uasset")]
    if path.split("/")[4] == "wall_clock":
        continue
    mesh = unreal.load_asset(path)
    changed = False
    for i, s in enumerate(mesh.static_materials):  # copies: write back with set_material, not by editing them
        mat = s.material_interface
        if str(s.material_slot_name).endswith("_glass") or (mat and mat.get_name().endswith("_glass")):
            if mat != GLASS:
                mesh.set_material(i, GLASS)
                changed = True
        elif mat and isinstance(mat, unreal.MaterialInstanceConstant) and mat.get_editor_property("parent") != CUTOUT and any(
                "alpha" in t.parameter_value.get_name() for t in mat.get_editor_property("texture_parameter_values")
                if str(t.parameter_info.name) == "BaseColorTexture" and t.parameter_value):
            mel.set_material_instance_parent(mat, CUTOUT)
            unreal.EditorAssetLibrary.save_loaded_asset(mat, only_if_is_dirty=False)
            unreal.log(f"GLASS cut-out {mat.get_name()}")
        elif str(s.material_slot_name).endswith("_artwork") and mat and not mat.get_name().endswith("_Picture"):
            pic = picture(mat)
            if pic:
                mesh.set_material(i, pic)
                changed = True
    if changed:
        unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False)
        unreal.log(f"GLASS fixed {mesh.get_name()}")

# Nanite draws only opaque and masked materials with the Nanite usage flag; a mesh with any other (the glTF cut-out
# and translucent parents, which live in engine plugin content and cannot be flagged) draws the default grey
# material in game. Those meshes render without Nanite.
for f in glob.glob(ROOT + "PolyHaven/Models/**/StaticMeshes/*.uasset", recursive=True):
    mesh = unreal.load_asset("/Game/" + f[len(ROOT):-len(".uasset")])
    ns = mesh.get_editor_property("nanite_settings")
    if not ns.enabled:
        continue
    bad = [s.material_interface.get_name() for s in mesh.static_materials if s.material_interface and
           not s.material_interface.get_base_material().get_editor_property("used_with_nanite")]
    if bad:
        ns.enabled = False
        mesh.set_editor_property("nanite_settings", ns)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False)
        unreal.log(f"GLASS no Nanite {mesh.get_name()}: {bad}")
