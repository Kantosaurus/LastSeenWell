"""Tint each cast MetaHuman's default garment (crew-neck tee + shorts) to a muted dark colour, so they read as
dressed people rather than a fitting lineup. Edits only /Game/MetaHumans/<Name>/Clothing/MI_*; re-runnable.
"""
import unreal

# linear RGB, kept dark and desaturated so firelight sits on them rather than blowing out
WARDROBE = {
    "Rhea":    ((0.020, 0.030, 0.060), (0.015, 0.018, 0.030)),   # paramedic navy
    "Julian":  ((0.030, 0.030, 0.034), (0.018, 0.018, 0.020)),   # charcoal
    "Leo":     ((0.045, 0.048, 0.028), (0.020, 0.020, 0.016)),   # olive
    "Vance":   ((0.028, 0.034, 0.044), (0.016, 0.017, 0.020)),   # slate
    "Kessler": ((0.012, 0.012, 0.014), (0.010, 0.010, 0.012)),   # security black
    "Claire":  ((0.055, 0.026, 0.028), (0.018, 0.016, 0.018)),   # muted maroon
}
PARAMS = ("diffuse_color_1", "diffuse_color_2", "C_color", "B_diffuse_color_1")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
reg = unreal.AssetRegistryHelpers.get_asset_registry()

for name, (shirt, shorts) in WARDROBE.items():
    for ad in reg.get_assets_by_path(f"/Game/MetaHumans/{name}/Clothing", recursive=True):
        n = str(ad.asset_name)
        if not n.startswith("MI_") or not (n.endswith("_Shirt") or n.endswith("_Short")):
            continue
        mi = unreal.load_asset(str(ad.package_name))
        rgb = shirt if n.endswith("_Shirt") else shorts
        for p in PARAMS:
            mel.set_material_instance_vector_parameter_value(mi, p, unreal.LinearColor(*rgb, 1.0))
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi)
        print("DRESS", name, n, rgb)
