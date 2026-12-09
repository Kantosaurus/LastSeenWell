"""Recolour each cast member's built outfit materials (MetaHumans/<Name>/Clothing/MI_WI_OA_*) away from
the packs' default blue/tan, so each character reads as their own person. Linear RGB, kept muted.
A rebuild (build_loop.sh) regenerates these MIs, so re-run this after any rebuild.
"""
import unreal

# name -> [(material-name fragment, primary, secondary)]
PALETTE = {
    "Rhea":    [("TshirtLngSlv", (0.016, 0.026, 0.062), (0.022, 0.034, 0.075)),     # paramedic navy
                ("Cargopants",   (0.034, 0.036, 0.030), (0.028, 0.030, 0.026)),     # dark olive-grey
                ("Boots",        (0.020, 0.018, 0.016), (0.030, 0.026, 0.022))],
    "Julian":  [("Hoodie",       (0.300, 0.280, 0.250), (0.260, 0.245, 0.220)),     # pale oat
                ("CasualSneakers", (0.400, 0.390, 0.370), (0.300, 0.290, 0.270))],
    "Leo":     [("Sweater",      (0.170, 0.105, 0.028), (0.140, 0.085, 0.022)),     # burnt mustard
                ("Loafers",      (0.060, 0.034, 0.018), (0.050, 0.030, 0.016))],
    "Vance":   [("TshirtTkLngSlv", (0.030, 0.032, 0.036), (0.034, 0.036, 0.040)),   # charcoal
                ("Oxfords",      (0.030, 0.020, 0.014), (0.024, 0.016, 0.012))],
    "Kessler": [("Jacket",       (0.020, 0.020, 0.023), (0.032, 0.032, 0.036)),     # security black
                ("Pants",        (0.024, 0.024, 0.026), (0.030, 0.030, 0.032)),
                ("Shoes",        (0.015, 0.015, 0.016), (0.022, 0.022, 0.024))],
    "Claire":  [("Tshirt3QSlv",  (0.085, 0.022, 0.028), (0.070, 0.020, 0.024)),     # muted burgundy
                ("Flats",        (0.022, 0.020, 0.020), (0.030, 0.028, 0.028))],
    # side roles and shared extras (2026-12-08)
    "Agnes":   [("Sweater",      (0.120, 0.105, 0.130), (0.100, 0.090, 0.110)),     # faded lilac cardigan
                ("Jeansakn",     (0.060, 0.058, 0.055), (0.050, 0.048, 0.046)),     # grey slacks
                ("Flats",        (0.040, 0.026, 0.018), (0.034, 0.022, 0.016))],
    "Priya":   [("TshirtLngCufSlv", (0.012, 0.060, 0.058), (0.014, 0.052, 0.050)),  # deep teal
                ("Flats",        (0.020, 0.018, 0.018), (0.028, 0.026, 0.026))],
    "Faizal":  [("CrewnecktTk",  (0.010, 0.016, 0.040), (0.014, 0.020, 0.046)),     # night-shift navy
                ("Jeansmcf",     (0.022, 0.022, 0.024), (0.026, 0.026, 0.028)),
                ("Oxfords",      (0.012, 0.010, 0.010), (0.018, 0.016, 0.014))],
    "Wren":    [("TshirtPushCufSlv", (0.030, 0.040, 0.022), (0.026, 0.034, 0.020)), # moss
                ("Cargopants",   (0.040, 0.034, 0.026), (0.034, 0.030, 0.022)),     # khaki
                ("Boots",        (0.016, 0.014, 0.012), (0.024, 0.020, 0.018))],
    "Kelvin":  [("TshirtTkPushCufSlv", (0.380, 0.380, 0.370), (0.330, 0.330, 0.320)),  # office white
                ("Loafers",      (0.020, 0.012, 0.008), (0.016, 0.010, 0.006))],
    "Walter":  [("TshirtTkLngCufSlv", (0.110, 0.140, 0.180), (0.095, 0.120, 0.155)),   # pale blue
                ("Jeansmcf",     (0.040, 0.036, 0.030), (0.034, 0.030, 0.026)),
                ("Oxfords",      (0.030, 0.018, 0.010), (0.024, 0.014, 0.008))],
    "Lani":    [("TshirtTk3QSlv", (0.140, 0.040, 0.014), (0.120, 0.034, 0.012)),    # rust
                ("CasualSneakers", (0.400, 0.390, 0.370), (0.300, 0.290, 0.270))],
    "Sunita":  [("Crewneckt",    (0.060, 0.022, 0.060), (0.050, 0.018, 0.050)),     # plum
                ("Jeansakn",     (0.030, 0.030, 0.034), (0.026, 0.026, 0.030)),
                ("Flats",        (0.030, 0.020, 0.016), (0.026, 0.018, 0.014))],
    "Jorge":   [("Crewneckt",    (0.070, 0.016, 0.012), (0.060, 0.014, 0.010)),     # brick red
                ("Cargopants",   (0.026, 0.026, 0.024), (0.022, 0.022, 0.020)),
                ("Boots",        (0.030, 0.020, 0.012), (0.024, 0.016, 0.010))],
    "Vivian":  [("TshirtLngSlv", (0.300, 0.250, 0.200), (0.260, 0.220, 0.175)),     # sand
                ("Jeansakn",     (0.018, 0.020, 0.030), (0.016, 0.018, 0.026))],
}
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
reg = unreal.AssetRegistryHelpers.get_asset_registry()

for name, rules in PALETTE.items():
    for ad in reg.get_assets_by_path(f"/Game/MetaHumans/{name}/Clothing", recursive=True):
        n = str(ad.asset_name)
        if not n.startswith("MI_WI_OA_"):
            continue
        rule = next((r for r in rules if r[0] in n), None)
        if rule is None:
            continue
        mi = unreal.load_asset(str(ad.package_name))
        have = {str(v) for v in mel.get_vector_parameter_names(mi)}
        _, a, b = rule
        for param, rgb in (("diffuse_color_1", a), ("diffuse_color_2", b), ("B_diffuse_color_1", b),
                           ("C_color", tuple(c * 0.8 for c in b))):
            if param in have:
                mel.set_material_instance_vector_parameter_value(mi, param, unreal.LinearColor(*rgb, 1.0))
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi)
        print("RECOLOR", name, n)
