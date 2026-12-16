"""Every kit "screen" shows the Aegis console (assets/art/screens/screen_ui.png, Scripts/make_screens.py) instead of a flat
glow: imports it as /Game/Chapters/Materials/T_ScreenUI, builds M_ScreenTex (the picture as light, black glass), and
reparents MI_screen to it, so the maps already built pick it up with no rebuild. The same for the frosted day window
(material "day", assets/art/screens/frosted_day.png): sky, trees and the glass's grain instead of a flat white glow. Re-runnable. Run: Scripts/ue.sh py Scripts/screen_material.py"""
import os
import unreal

DIR = "/Game/Chapters/Materials"
ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "art", "screens")
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def texture(png, name):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(ART, png))
    task.set_editor_property("destination_path", DIR)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    tools.import_asset_tasks([task])
    return unreal.load_asset(f"{DIR}/{name}")


tex = texture("screen_ui.png", "T_ScreenUI")
path = f"{DIR}/M_ScreenTex"
m = unreal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset("M_ScreenTex", DIR, unreal.Material, unreal.MaterialFactoryNew())
mel.delete_all_material_expressions(m)
pic = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 0)
pic.set_editor_property("parameter_name", "Screen")
pic.set_editor_property("texture", tex)
glow = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 250)
glow.set_editor_property("parameter_name", "Glow")
glow.set_editor_property("default_value", 1.6)
mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 100)
mel.connect_material_expressions(pic, "RGB", mul, "A")
mel.connect_material_expressions(glow, "", mul, "B")
mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
black = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -250, -150)
black.set_editor_property("constant", unreal.LinearColor(0.01, 0.01, 0.012, 1))
mel.connect_material_property(black, "", unreal.MaterialProperty.MP_BASE_COLOR)
rough = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 300)
rough.set_editor_property("r", 0.4)   # anti-glare panel: at 0.12 each ceiling light sat on it as a white disc
mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
m.set_editor_property("used_with_nanite", True)
mel.recompile_material(m)
eal.save_asset(path, only_if_is_dirty=False)

for mi_name, t, g in (("MI_screen", tex, 1.6), ("MI_day", texture("frosted_day.png", "T_FrostedDay"), 3.0)):
    p = f"{DIR}/{mi_name}"
    mi = unreal.load_asset(p) if eal.does_asset_exist(p) else tools.create_asset(mi_name, DIR, unreal.MaterialInstanceConstant,
                                                                                  unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", m)
    mel.set_material_instance_texture_parameter_value(mi, "Screen", t)
    mel.set_material_instance_scalar_parameter_value(mi, "Glow", g)   # the frosted pane: ~2.4 at the top, as the flat glow was
    mel.update_material_instance(mi)
    eal.save_asset(p, only_if_is_dirty=False)   # a Python edit leaves the package clean
    unreal.log(f"SCREEN: {mi_name} -> M_ScreenTex ({t.get_name()}, glow {g})")
