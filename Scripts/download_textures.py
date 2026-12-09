"""Download Mum's source skin textures from Epic's cloud (required before assembly). Non-blocking."""
import unreal

character = unreal.load_asset("/Game/Characters/Mum/Mum")
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if not sub.is_object_added_for_editing(character) and not sub.try_add_object_to_edit(character):
    raise RuntimeError("Mum is open elsewhere")
params = unreal.MetaHumanCharacterTextureRequestParams()
params.blocking = False
params.report_progress = True
sub.request_texture_sources(character, params)
print("texture download requested")
