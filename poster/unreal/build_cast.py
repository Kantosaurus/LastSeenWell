"""Create and build MetaHumans for the cast, the same way Scripts/create_mum.py + build_mum.py made Maya.

Run headless (editor commandlet):
  UnrealEditor-Cmd LastSeenWell.uproject -run=pythonscript -script=<this file> -unattended -nosplash
Each character: duplicate the approved preset to /Game/Characters/<Name>/<Name>, then build it
(cinematic pipeline) into /Game/MetaHumans/<Name>. Already-built characters are skipped, so a
re-run after a crash continues where it stopped. Casting approved 2026-11-26.
"""
import unreal

PRESETS = "/MetaHumanCharacter/Optional/Presets/"
CAST = [("Rhea", "Tuya"), ("Julian", "Mateo"), ("Leo", "Bo"), ("Vance", "Bruce"), ("Kessler", "Etta"), ("Claire", "Celeste")]

eal = unreal.EditorAssetLibrary
# a commandlet starts before the plugin's preset folder is in the asset registry
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([PRESETS.rstrip("/")], True)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)

for name, preset in CAST:
    dest = f"/Game/Characters/{name}/{name}"
    if eal.does_directory_exist(f"/Game/MetaHumans/{name}") and eal.list_assets(f"/Game/MetaHumans/{name}", recursive=True):
        print(f"CAST skip {name}: already built")
        continue
    if not eal.does_asset_exist(dest):
        if not eal.duplicate_asset(PRESETS + preset, dest):
            raise RuntimeError(f"could not duplicate {preset}")
        eal.save_asset(dest)
    character = unreal.load_asset(dest)
    if not sub.is_object_added_for_editing(character) and not sub.try_add_object_to_edit(character):
        raise RuntimeError(f"{name} is open elsewhere")
    try:
        if not sub.can_build_meta_human(character, True):
            raise RuntimeError(f"{name} can't be built (see log)")
        params = unreal.MetaHumanCharacterEditorBuildParameters()
        params.pipeline_type = unreal.MetaHumanDefaultPipelineType.CINEMATIC
        params.absolute_build_path = "/Game/MetaHumans"
        params.common_folder_path = "/Game/MetaHumans/Common"
        params.enable_wardrobe_item_validation = False
        sub.build_meta_human(character=character, params=params)
        print(f"CAST built {name} from {preset}")
    finally:
        if sub.is_object_added_for_editing(character):
            sub.remove_object_to_edit(character)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)

reg = unreal.AssetRegistryHelpers.get_asset_registry()
built = reg.get_assets_by_path("/Game/MetaHumans", recursive=True)
print("CAST blueprints:", sorted(str(a.package_name) for a in built if str(a.asset_name).startswith("BP_")))
