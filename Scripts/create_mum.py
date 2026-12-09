"""Duplicate a MetaHuman preset into the project as Mum and report whether it can be built."""
import unreal

PRESET = "/MetaHumanCharacter/Optional/Presets/Sook-ja"
DEST = "/Game/Characters/Mum/Mum"

eal = unreal.EditorAssetLibrary
if not eal.does_asset_exist(DEST):
    eal.duplicate_asset(PRESET, DEST)
    eal.save_asset(DEST)
character = unreal.load_asset(DEST)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if not sub.try_add_object_to_edit(character):
    raise RuntimeError("Mum is already open for editing")
try:
    print("can build:", sub.can_build_meta_human(character, True))
finally:
    sub.remove_object_to_edit(character)
