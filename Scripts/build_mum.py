"""Assemble the rigged Mum character into a Blueprint (cinematic pipeline, for the close-up droop)."""
import unreal

character = unreal.load_asset("/Game/Characters/Mum/Mum")
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if not sub.is_object_added_for_editing(character) and not sub.try_add_object_to_edit(character):
    raise RuntimeError("Mum is open elsewhere")
try:
    if not sub.can_build_meta_human(character, True):
        raise RuntimeError("Mum can't be built yet (see log)")
    params = unreal.MetaHumanCharacterEditorBuildParameters()
    params.pipeline_type = unreal.MetaHumanDefaultPipelineType.CINEMATIC
    params.absolute_build_path = "/Game/MetaHumans"
    params.common_folder_path = "/Game/MetaHumans/Common"
    params.enable_wardrobe_item_validation = False
    sub.build_meta_human(character=character, params=params)
finally:
    if sub.is_object_added_for_editing(character):
        sub.remove_object_to_edit(character)

reg = unreal.AssetRegistryHelpers.get_asset_registry()
built = reg.get_assets_by_path("/Game/MetaHumans", recursive=True)
print("built:", sorted(str(a.package_name) for a in built if "BP_" in str(a.asset_name) or "Ctrl" in str(a.asset_name) or "ControlRig" in str(a.asset_name)))
