"""Place BP_Mum in front of the bath, facing the mirror, and list the rig controls the pose/droop will key."""
import re
import unreal

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
mum = by_label.get("Mum")
if not mum:
    bp = unreal.load_asset("/Game/MetaHumans/Mum/BP_Mum")
    mum = actors.spawn_actor_from_object(bp, unreal.Vector(97, 70, 0), unreal.Rotator(0, 0, 0))
    mum.set_actor_label("Mum")
    mum.set_folder_path("Mum")
print("components:", [(c.get_name(), c.get_class().get_name()) for c in mum.get_components_by_class(unreal.SceneComponent)])
for c in mum.get_components_by_class(unreal.SkeletalMeshComponent):
    print(" ", c.get_name(), "rel", c.get_relative_transform().rotation.rotator(), "anim", c.get_animation_mode())

for path in ("/Game/MetaHumans/Common/Face/Face_ControlBoard_CtrlRig", "/Game/MetaHumans/Common/Common/MetaHuman_ControlRig"):
    hier = unreal.load_asset(path).get_hierarchy()
    names = [str(k.name) for k in hier.get_controls()]
    pick = [n for n in names if re.search(r"(_R_mouth|_R_eye|_R_nose|_R_cheek|_C_jaw|_R_brow|body|pelvis|ik|arm|spine|neck|head|switch|pole|hand_._fk|clavicle)", n, re.I)]
    print(path.split("/")[-1], len(names), "controls:", " ".join(pick))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
