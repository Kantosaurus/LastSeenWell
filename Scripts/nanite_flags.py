"""Run after Scripts/nanite_polyhaven.py (which moves engine-content parents into /Game). Every opaque or masked surface
base material in /Game gets the Nanite usage flag, saved: without it a cooked build drops the whole mesh out of Nanite
onto its coarse fallback mesh (the packaged log's "missing usage flag Nanite"), and instances inherit the flag from
their base on load. Scripts/ue.sh py Scripts/nanite_flags.py"""
import unreal

eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
DRAWS = (unreal.BlendMode.BLEND_OPAQUE, unreal.BlendMode.BLEND_MASKED)
assets = unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path("/Game", recursive=True)
flagged, outside = 0, set()
for d in assets:
    kind = str(d.asset_class_path.asset_name)
    if kind == "Material":
        m = d.get_asset()
        if (m.get_editor_property("material_domain") != unreal.MaterialDomain.MD_SURFACE or
                m.get_editor_property("blend_mode") not in DRAWS or m.get_editor_property("used_with_nanite")):
            continue
        m.set_editor_property("used_with_nanite", True)
        mel.recompile_material(m)
        eal.save_loaded_asset(m, only_if_is_dirty=False)
        flagged += 1
    elif kind == "MaterialInstanceConstant":
        b = d.get_asset().get_base_material()
        if b and not b.get_path_name().startswith("/Game/"):
            outside.add(b.get_path_name())
print(f"NANITE FLAGS: {flagged} base materials flagged; bases outside /Game: {sorted(outside)}")
