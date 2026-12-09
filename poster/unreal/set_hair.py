"""Swaps a character's groom before its build (headless: Scripts/ue.sh py). Kelvin's preset hair
(Hair_S_CurlyFade) runs the GPU out of memory while the build renders its thumbnail (3 crashes, 2026-12-09),
so he gets the light buzz cut Mum and Kessler wear. Rebuild afterwards (build_loop.sh)."""
import unreal

HAIR = {"Kelvin": "/MetaHumanCharacter/Optional/Grooms/Bindings/Hair/WI_Hair_S_BuzzCut"}

for name, path in HAIR.items():
    char = unreal.load_asset(f"/Game/Characters/{name}/{name}")
    coll = char.get_editor_property("internal_collection")
    inst = coll.get_editor_property("default_instance")
    wi = unreal.load_asset(path)
    found = list(coll.get_item_keys_for_wardrobe_item(wi))
    key = found[0] if found else coll.try_add_item_from_wardrobe_item("Hair", wi)
    if key is None:
        raise RuntimeError(f"{name}: could not add {path}")
    char.modify()
    inst.set_single_slot_selection("Hair", key)
    unreal.EditorAssetLibrary.save_loaded_asset(char)
    hair = [str(d.get_editor_property("selection").get_selected_item_path()) for d in inst.get_slot_selection_data()
            if str(d.get_editor_property("selection").get_editor_property("slot_name")) == "Hair"]
    print("HAIR", name, "->", path.rsplit("/", 1)[-1], "| hair slot:", hair)
