"""Give each cast MetaHuman its own outfit from the Fab packs unpacked into /Game/Outfits (Epic, free).
Replaces the default tee+shorts in the character's "Outfits" slot. Rebuild afterwards (build_loop.sh)
for BP_<Name> to pick it up. Maya ("Mum") is left alone: the prologue's sequences are bound to her build.
"""
import unreal

O = "/Game/Outfits/"
DRESS = {
    "Rhea":    ["OA_TshirtLngSlv/WI_OA_TshirtLngSlv", "Cargopants/WI_OA_Cargopants", "Boots/WI_OA_Boots"],
    "Julian":  ["Hoodie/WI_OA_Hoodie", "Jeans_slm/WI_OA_Jeans_slm", "CasualSneakers/WI_OA_CasualSneakers"],
    "Leo":     ["Sweater/WI_OA_Sweater", "Jeans/WI_OA_Jeans", "Loafers/WI_OA_Loafers"],
    "Vance":   ["OA_TshirtTkLngSlv/WI_OA_TshirtTkLngSlv", "Jeansmcf/WI_OA_Jeansmcf", "Oxfords/WI_OA_Oxfords"],
    "Kessler": ["techwearOutfit/WI_OA_techwearOutfit"],
    "Claire":  ["OA_Tshirt3QSlv/WI_OA_Tshirt3QSlv", "Jeans/WI_OA_Jeans", "Flats/WI_OA_Flats"],
    # the game's side roles and shared extras (2026-12-08)
    "Agnes":   ["Sweater/WI_OA_Sweater", "Jeansakn/WI_OA_Jeansakn", "Flats/WI_OA_Flats"],
    "Priya":   ["OA_TshirtLngCufSlv/WI_OA_TshirtLngCufSlv", "Jeans_slm/WI_OA_Jeans_slm", "Flats/WI_OA_Flats"],
    "Faizal":  ["OA_CrewnecktTk/WI_OA_CrewnecktTk", "Jeansmcf/WI_OA_Jeansmcf", "Oxfords/WI_OA_Oxfords"],
    "Wren":    ["OA_TshirtPushCufSlv/WI_OA_TshirtPushCufSlv", "Cargopants/WI_OA_Cargopants", "Boots/WI_OA_Boots"],
    "Kelvin":  ["OA_TshirtTkPushCufSlv/WI_OA_TshirtTkPushCufSlv", "Jeans/WI_OA_Jeans", "Loafers/WI_OA_Loafers"],
    "Walter":  ["OA_TshirtTkLngCufSlv/WI_OA_TshirtTkLngCufSlv", "Jeansmcf/WI_OA_Jeansmcf", "Oxfords/WI_OA_Oxfords"],
    "Lani":    ["OA_TshirtTk3QSlv/WI_OA_TshirtTk3QSlv", "Jeans_slm/WI_OA_Jeans_slm", "CasualSneakers/WI_OA_CasualSneakers"],
    "Sunita":  ["OA_Crewneckt/WI_OA_Crewneckt", "Jeansakn/WI_OA_Jeansakn", "Flats/WI_OA_Flats"],
    "Jorge":   ["OA_Crewneckt/WI_OA_Crewneckt", "Cargopants/WI_OA_Cargopants", "Boots/WI_OA_Boots"],
    "Vivian":  ["OA_TshirtLngSlv/WI_OA_TshirtLngSlv", "Jeansakn/WI_OA_Jeansakn", "CasualSneakers/WI_OA_CasualSneakers"],
}
SLOT = "Outfits"
eal = unreal.EditorAssetLibrary
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(["/Game/Outfits"], True)

import os
HERE = os.path.dirname(os.path.abspath(__file__))
BUILT = set(open(os.path.join(HERE, "built.txt")).read().split()) if os.path.exists(os.path.join(HERE, "built.txt")) else set()
for name, items in DRESS.items():
    if name in BUILT or not eal.does_asset_exist(f"/Game/Characters/{name}/{name}"):  # built already, or not rigged yet
        continue
    char = unreal.load_asset(f"/Game/Characters/{name}/{name}")
    coll = char.get_editor_property("internal_collection")
    inst = coll.get_editor_property("default_instance")
    keys = []
    for path in items:
        wi = unreal.load_asset(O + path)
        if wi is None:
            raise RuntimeError(f"missing wardrobe item {path}")
        found = list(coll.get_item_keys_for_wardrobe_item(wi))
        key = found[0] if found else coll.try_add_item_from_wardrobe_item(SLOT, wi)
        if key is None:
            raise RuntimeError(f"{name}: could not add {path}")
        keys.append(key)
    char.modify()
    inst.set_single_slot_selection(SLOT, keys[0])           # drops OA_DefaultGarment
    for k in keys[1:]:
        sel = unreal.MetaHumanPipelineSlotSelection()
        for field, value in (("slot_name", SLOT), ("selected_item", k)):
            sel.set_editor_property(field, value)
        if not inst.try_add_slot_selection(sel):
            raise RuntimeError(f"{name}: could not also select {coll.get_item_display_name(k)}")
    eal.save_loaded_asset(char)
    chosen = [str(d.get_editor_property("selection").get_selected_item_path()) for d in inst.get_slot_selection_data()]
    print("OUTFIT", name, "->", [p.rsplit("/", 1)[-1] for p in items], "| selected:", chosen)
