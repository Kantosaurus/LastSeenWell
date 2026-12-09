"""Probe: can the UE5 mannequin's walk/idle play on Mum's MetaHuman body? Read-only."""
import unreal

def bones(skel):
    mesh = skel.get_editor_property("preview_mesh") if hasattr(skel, "get_editor_property") else None
    return mesh

body = unreal.load_asset("/Game/MetaHumans/Mum/Body/SKM_Mum_BodyMesh")
manny = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
mh_skel, mn_skel = body.skeleton, manny.skeleton
print("PROBE skeletons:", mh_skel.get_path_name(), mn_skel.get_path_name())

lib = unreal.SkeletalMeshEditorSubsystem if hasattr(unreal, "SkeletalMeshEditorSubsystem") else None
def names(mesh):
    n = mesh.get_editor_property("ref_skeleton") if False else None
    out = []
    try:
        cnt = unreal.EditorSkeletalMeshLibrary.get_num_bones(mesh) if hasattr(unreal, "EditorSkeletalMeshLibrary") else 0
    except Exception as e:
        cnt = 0
    return cnt

for m in (body, manny):
    try:
        print("PROBE", m.get_name(), "bones:", m.get_editor_property("skeleton").get_name())
    except Exception as e:
        print("PROBE err", e)

# bone names via the skeleton's reference pose helpers
for label, skel in (("MH", mh_skel), ("Manny", mn_skel)):
    for fn in ("get_bone_names", "get_reference_pose"):
        print("PROBE", label, fn, hasattr(skel, fn))
    props = [p for p in dir(skel) if "compat" in p.lower()]
    print("PROBE", label, "compat attrs:", props)

anim_lib = unreal.AnimationLibrary
walk = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd")
idle = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
for a in (walk, idle):
    print("PROBE anim", a.get_name(), "len", a.get_editor_property("sequence_length") if hasattr(a, "get_editor_property") else "?")
try:
    mh_names = set(str(n) for n in anim_lib.get_animation_track_names(walk))
    print("PROBE walk tracks:", len(mh_names), sorted(mh_names)[:8])
except Exception as e:
    print("PROBE tracks err", e)

rtg = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/RTG_MH_IKRig")
ikr = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
print("PROBE rtg:", rtg.get_class().get_name() if rtg else None, "ikrig:", ikr.get_class().get_name() if ikr else None)
for name in ("IKRetargeterController", "IKRigController", "IKRetargetBatchOperation"):
    print("PROBE has", name, hasattr(unreal, name))
if rtg and hasattr(unreal, "IKRetargeterController"):
    c = unreal.IKRetargeterController.get_controller(rtg)
    print("PROBE rtg methods:", [m for m in dir(c) if not m.startswith("_")][:60])
    for side in (unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET):
        try:
            print("PROBE rtg rig", side, c.get_ik_rig(side).get_path_name() if c.get_ik_rig(side) else None)
        except Exception as e:
            print("PROBE rtg rig err", e)
if hasattr(unreal, "IKRetargetBatchOperation"):
    print("PROBE batch methods:", [m for m in dir(unreal.IKRetargetBatchOperation) if not m.startswith("_")])

# Mum's components as placed in the level
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Maps/Prologue")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mum = next(a for a in actors.get_all_level_actors() if a.get_actor_label() == "Mum")
print("PROBE mum at", mum.get_actor_location(), mum.get_actor_rotation(), mum.get_class().get_name())
for c in mum.get_components_by_class(unreal.SceneComponent):
    extra = ""
    if isinstance(c, unreal.SkeletalMeshComponent):
        sm = c.get_editor_property("skeletal_mesh_asset") if hasattr(c, "get_editor_property") else None
        extra = f" mesh={sm.get_name() if sm else None} mode={c.get_editor_property('animation_mode')}"
    print("PROBE comp", c.get_name(), c.get_class().get_name(), "rel", c.get_editor_property("relative_location"), c.get_editor_property("relative_rotation"), extra)
b = mum.get_actor_bounds(False)
print("PROBE mum bounds", b)
