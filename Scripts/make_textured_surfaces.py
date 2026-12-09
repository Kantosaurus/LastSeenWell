"""World-aligned scanned surfaces for the chapter kit (Fab Megascans, docs/third-party-assets.md). Re-runnable.

The kit builds rooms from scaled cubes, so a UV-mapped scan would stretch. M_SurfaceTex projects the textures in world
space (one repeat every TileSize cm), so a 5 m floor and a 30 cm stool get the same grain. chapter_kit.TEXTURED says
which kit materials use it.
    Scripts/ue.sh py Scripts/make_textured_surfaces.py
"""
import unreal

DIR = "/Game/Chapters/Materials"
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
FN = "/Engine/Functions/Engine_MaterialFunctions01/Texturing"
SCANS = "/Game/Fab/Megascans/Surfaces"


def build_master():
    path = f"{DIR}/M_SurfaceTex"
    if EAL.does_asset_exist(path):
        EAL.delete_asset(path)  # rebuilt from this script, never hand-edited
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_SurfaceTex", DIR, unreal.Material, unreal.MaterialFactoryNew())

    def expr(cls, x, y):
        return MEL.create_material_expression(m, cls, x, y)

    def tex_param(name, default, x, y, sampler=None):
        e = expr(unreal.MaterialExpressionTextureObjectParameter, x, y)
        e.set_editor_property("parameter_name", name)
        e.set_editor_property("texture", unreal.load_asset(default))
        if sampler:
            e.set_editor_property("sampler_type", sampler)
        return e

    def func(name, x, y):
        e = expr(unreal.MaterialExpressionMaterialFunctionCall, x, y)
        e.set_material_function(unreal.load_asset(f"{FN}/{name}"))
        return e

    t = "/Game/Fab/Megascans/Surfaces/Terrazzo_Tiles_tjqledaew/Medium/tjqledaew_tier_2/Textures/T_tjqledaew_2K"
    base = tex_param("BaseTex", t + "_B", -900, -300)
    norm = tex_param("NormalTex", t + "_N", -900, 0, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    orm = tex_param("ORMTex", t + "_ORM", -900, 300, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)  # Megascans ORM is TC_Masks
    tile = expr(unreal.MaterialExpressionVectorParameter, -900, 550)
    tile.set_editor_property("parameter_name", "TileSize")
    tile.set_editor_property("default_value", unreal.LinearColor(200, 200, 200, 0))
    tint = expr(unreal.MaterialExpressionVectorParameter, -300, -450)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    rough = expr(unreal.MaterialExpressionScalarParameter, -300, 450)
    rough.set_editor_property("parameter_name", "RoughnessScale")
    rough.set_editor_property("default_value", 1.0)

    size = expr(unreal.MaterialExpressionComponentMask, -750, 550)  # the functions take a float3 size
    for c, on in (("r", True), ("g", True), ("b", True), ("a", False)):
        size.set_editor_property(c, on)
    MEL.connect_material_expressions(tile, "", size, "")
    wb, wn, wo = func("WorldAlignedTexture", -550, -300), func("WorldAlignedNormal", -550, 0), func("WorldAlignedTexture", -550, 300)
    for f, tx in ((wb, base), (wn, norm), (wo, orm)):
        MEL.connect_material_expressions(tx, "", f, "TextureObject")
        MEL.connect_material_expressions(size, "", f, "TextureSize")

    def scalar(name, default, x, y):
        e = expr(unreal.MaterialExpressionScalarParameter, x, y)
        e.set_editor_property("parameter_name", name)
        e.set_editor_property("default_value", default)
        return e

    # TextureColour: 1 = the scan's own colour (terrazzo, tiles), near 0 = flat paint in Tint over the scan's grain
    colour = expr(unreal.MaterialExpressionMultiply, -300, -300)
    MEL.connect_material_expressions(wb, "XYZ Texture", colour, "A")
    MEL.connect_material_expressions(tint, "", colour, "B")
    mix = expr(unreal.MaterialExpressionLinearInterpolate, -150, -300)
    MEL.connect_material_expressions(tint, "", mix, "A")
    MEL.connect_material_expressions(colour, "", mix, "B")
    MEL.connect_material_expressions(scalar("TextureColour", 1.0, -300, -150), "", mix, "Alpha")
    MEL.connect_material_property(mix, "", unreal.MaterialProperty.MP_BASE_COLOR)
    # NormalAmount: how much of the scan's relief shows
    flat = expr(unreal.MaterialExpressionConstant3Vector, -300, -60)
    flat.set_editor_property("constant", unreal.LinearColor(0, 0, 1, 0))
    bump = expr(unreal.MaterialExpressionLinearInterpolate, -150, 0)
    MEL.connect_material_expressions(flat, "", bump, "A")
    MEL.connect_material_expressions(wn, "XYZ Texture", bump, "B")
    MEL.connect_material_expressions(scalar("NormalAmount", 1.0, -300, 60), "", bump, "Alpha")
    MEL.connect_material_property(bump, "", unreal.MaterialProperty.MP_NORMAL)

    def channel(r, g, b, y):
        mask = expr(unreal.MaterialExpressionComponentMask, -300, y)
        mask.set_editor_property("r", r); mask.set_editor_property("g", g); mask.set_editor_property("b", b)
        mask.set_editor_property("a", False)
        MEL.connect_material_expressions(wo, "XYZ Texture", mask, "")
        return mask

    ao, metal = channel(True, False, False, 200), channel(False, False, True, 600)
    rmask = channel(False, True, False, 400)
    r = expr(unreal.MaterialExpressionMultiply, -150, 400)
    MEL.connect_material_expressions(rmask, "", r, "A")
    MEL.connect_material_expressions(rough, "", r, "B")
    MEL.connect_material_property(ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
    MEL.recompile_material(m)
    EAL.save_asset(path)
    return m


if __name__ == "__main__":
    master = build_master()
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import chapter_kit  # noqa: E402  (the instances live with the kit's other materials)
    for name in chapter_kit.TEXTURED:
        path = f"{DIR}/MI_{name}"
        if EAL.does_asset_exist(path):
            EAL.delete_asset(path)  # the old flat-colour instance; the kit remakes it from M_SurfaceTex
    print("SURFACES master built; textured kit materials:", sorted(chapter_kit.TEXTURED))


def plain_streaming():
    """Fab imports scans as virtual textures; the world-aligned functions sample ordinary ones."""
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import chapter_kit  # noqa: E402
    n = 0
    for tex, *_ in chapter_kit.TEXTURED.values():
        for suffix in ("_B", "_N", "_ORM"):
            t = unreal.load_asset(tex + suffix)
            if t and t.get_editor_property("virtual_texture_streaming"):
                t.set_editor_property("virtual_texture_streaming", False)
                EAL.save_asset(tex + suffix)
                n += 1
    print("SURFACES textures moved off virtual texturing:", n)


plain_streaming()
