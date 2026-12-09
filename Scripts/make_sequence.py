"""Build /Game/Prologue/LS_Droop: Mum seated on the bath edge holding the phone (constant pose),
and her right-sided facial droop keyed from none (frame 0) to full (frame 100).

The director scrubs this sequence as the player types, so the droop is the timeline.
"""
import unreal

SEQ = "/Game/Prologue/LS_Droop"
END = 100
FACE_RIG = "/Game/MetaHumans/Common/Face/Face_ControlBoard_CtrlRig"
BODY_RIG = "/Game/MetaHumans/Common/Common/MetaHuman_ControlRig"

# Central (stroke) facial palsy, right side: lower face droops, forehead spared.
DROOP_FLOATS = {
    "CTRL_R_mouth_cornerDepress": 0.8,
    "CTRL_R_mouth_lowerLipDepress": 0.35,
    "CTRL_R_mouth_stretch": 0.25,
    "CTRL_R_eye_blink": 0.15,
}
DROOP_VEC2 = {
    "CTRL_R_mouth_corner": unreal.Vector2D(0.0, -0.35),
    "CTRL_C_jaw": unreal.Vector2D(0.0, 0.08),
}

eal = unreal.EditorAssetLibrary
crs = unreal.ControlRigSequencerLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}


def call(fn, *args):
    """Unreal's Python raises on unrelated logged errors (e.g. MetaHuman asset loads) after the call has run."""
    try:
        return fn(*args)
    except RuntimeError as e:
        unreal.log_warning(f"ignored: {str(e)[:200]}")
        return None
mum = by_label["Mum"]

# --- staging: face the mirror; fix rotations from the first bathroom build ---
mum.set_actor_location_and_rotation(unreal.Vector(97, 70, 0), unreal.Rotator(pitch=0, yaw=-90, roll=0), False, True)
by_label["MirrorReflection"].set_actor_rotation(unreal.Rotator(pitch=90, yaw=0, roll=0), True)
by_label["ShotCamera"].set_actor_rotation(unreal.Rotator(pitch=-2, yaw=-10.5, roll=0), True)
for label in ("PhoneLight", "GlassCapture"):
    by_label[label].set_actor_location_and_rotation(unreal.Vector(101, 70, 108), unreal.Rotator(pitch=31, yaw=180, roll=0), False, True)

# --- sequence ---
if eal.does_asset_exist(SEQ):
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal.delete_asset(SEQ)
seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
    "LS_Droop", "/Game/Prologue", unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(30, 1))
seq.set_playback_start(0)
seq.set_playback_end(END)
call(unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence, seq)

seq.add_possessable(mum)
comps = {c.get_name(): c for c in mum.get_components_by_class(unreal.SkeletalMeshComponent)}
f0, f1 = unreal.FrameNumber(0), unreal.FrameNumber(END)


def rig_for(component_name, rig_path):
    binding = seq.add_possessable(comps[component_name])
    rig_class = unreal.load_asset(rig_path).generated_class()
    track = call(crs.find_or_create_control_rig_track, world, seq, rig_class, binding)
    if not track:
        track = binding.find_tracks_by_type(unreal.MovieSceneControlRigParameterTrack)[0]
    for proxy in crs.get_control_rigs(seq):
        if proxy.track == track:
            return proxy.control_rig
    raise RuntimeError(f"no control rig instance for {component_name}")


# face: droop from 0 to full
face = rig_for("Face", FACE_RIG)
for name, full in DROOP_FLOATS.items():
    crs.set_local_control_rig_float(seq, face, name, f0, 0.0, set_key=True)
    crs.set_local_control_rig_float(seq, face, name, f1, full, set_key=True)
for name, full in DROOP_VEC2.items():
    crs.set_local_control_rig_vector2d(seq, face, name, f0, unreal.Vector2D(0, 0), set_key=True)
    crs.set_local_control_rig_vector2d(seq, face, name, f1, full, set_key=True)

# body: seated on the bath rim, both hands at the phone (one key = constant pose)
body = rig_for("Body", BODY_RIG)
for side in ("l", "r"):
    crs.set_local_control_rig_float(seq, body, f"arm_{side}_fk_ik_switch", f0, 1.0, set_key=True)
# rig space: +Y forward, +Z up. Drop the hips onto the rim and back; IK feet stay planted.
crs.set_local_control_rig_euler_transform(seq, body, "body_ctrl", f0, unreal.EulerTransform(
    location=unreal.Vector(0, -25, -38), rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(1, 1, 1)), set_key=True)
crs.set_local_control_rig_euler_transform(seq, body, "spine_02_ctrl", f0, unreal.EulerTransform(
    location=unreal.Vector(0, 0, 0), rotation=unreal.Rotator(roll=0, pitch=0, yaw=0), scale=unreal.Vector(1, 1, 1)), set_key=True)
hand_rot = unreal.Rotator(pitch=-30, yaw=0, roll=0)
crs.set_control_rig_world_transform(seq, body, "hand_l_ik_ctrl", f0, unreal.Transform(unreal.Vector(96, 63, 96), hand_rot, unreal.Vector(1, 1, 1)), set_key=True)
crs.set_control_rig_world_transform(seq, body, "hand_r_ik_ctrl", f0, unreal.Transform(unreal.Vector(96, 78, 98), hand_rot, unreal.Vector(1, 1, 1)), set_key=True)

unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(END)
eal.save_asset(SEQ)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("sequence built")
