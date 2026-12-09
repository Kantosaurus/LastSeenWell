"""Request Epic's cloud auto-rig for Mum (joints + blendshapes, for close-up facial work).

Non-blocking so the editor stays responsive for the Epic sign-in; progress shows in the log.
"""
import unreal

character = unreal.load_asset("/Game/Characters/Mum/Mum")
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if not sub.is_object_added_for_editing(character) and not sub.try_add_object_to_edit(character):
    raise RuntimeError("Mum is open elsewhere")

params = unreal.MetaHumanCharacterAutoRiggingRequestParams()
params.blocking = False
params.report_progress = True
params.rig_type = unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
sub.request_auto_rigging(character, params)
print("auto-rig requested")
