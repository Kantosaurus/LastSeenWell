"""Key Mum's body in LS_Droop by writing the body control rig's channels directly (the
ControlRigSequencerLibrary setters store nothing on these MetaHuman rigs). The face droop and
her eyes live in droop_values.py. Runs in the editor or headless.

Frames 0..DROOP_END: seated on the bath rim holding the phone (constant; the director scrubs this
range as she types). DROOP_END..SLUMP_END: she slides off the rim to sit slumped on the floor
against the bath, head fallen to her right, hands on the tiles (the director plays this range).
"""
import math
import re
import unreal

LEVEL = "/Game/Maps/Prologue"
DROOP_END, SLUMP_END = 100, 175
# her left is world -Y, her right +Y; component space is +Y forward (world +X), +Z up
POSES = {
    "seated": {
        "body": unreal.Vector(0, -25, -38),            # hips onto the rim
        "feet": unreal.Vector(0, 0, 0),
        "hands": {"l": unreal.Vector(106, 64, 82), "r": unreal.Vector(106, 76, 84)},
        "poles": {"l": unreal.Vector(55, 40, 70), "r": unreal.Vector(55, 100, 70)},  # elbows by her sides
        "head": None,
    },
    "floor": {
        "body": unreal.Vector(0, -9, -82),             # sitting on the tiles, back against the bath panel
        "feet": unreal.Vector(0, 35, 0),               # legs slid out in front
        "hands": {"l": unreal.Vector(92, 44, 4), "r": unreal.Vector(94, 96, 6)},
        "poles": {"l": unreal.Vector(80, 20, 30), "r": unreal.Vector(80, 120, 30)},
        "head": unreal.Vector(-0.35, 1.0, -0.7),       # fallen forward and to her right
    },
}
# where the fingers should point, component space: forward (+Y), a little inward and up
FINGERS = {"l": unreal.Vector(-0.3, 1.0, 0.15), "r": unreal.Vector(0.3, 1.0, 0.15)}
FINGER_BONE = {"l": "middle_metacarpal_l", "r": "middle_metacarpal_r"}

world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
seq = unreal.load_asset("/Game/Prologue/LS_Droop")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mum = next(a for a in actors.get_all_level_actors() if a.get_actor_label() == "Mum")
body_comp = next(c for c in mum.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Body")


def channels(section):
    # channel names come back with a trailing _<n>; key by the control channel name
    return {re.sub(r"_\d+$", "", str(c.get_name())): c for c in section.get_all_channels()}


def key(type_, name):
    return unreal.RigElementKey(type=type_, name=name)


def key_transform(chans, hier, name, desired_component, frame):
    """Key a transform control so it sits at desired_component (component-space transform)."""
    offset = hier.get_global_control_offset_transform(key(unreal.RigElementType.CONTROL, name), False)
    local = desired_component.make_relative(offset)
    loc, rot = local.translation, local.rotation.rotator()
    for axis, v in (("Location.X", loc.x), ("Location.Y", loc.y), ("Location.Z", loc.z),
                    ("Rotation.X", rot.roll), ("Rotation.Y", rot.pitch), ("Rotation.Z", rot.yaw)):
        chans[f"{name}.{axis}"].add_key(unreal.FrameNumber(frame), v)


def turn(a, b):
    """Rotator that turns direction a onto direction b."""
    a, b = a.normal(), b.normal()
    axis = a.cross(b)
    if axis.length() < 1e-4:
        return unreal.Rotator(0, 0, 0)
    angle = math.degrees(math.acos(max(-1.0, min(1.0, a.dot(b)))))
    return unreal.MathLibrary.rotator_from_axis_and_angle(axis.normal(), angle)


body = next(p for p in unreal.ControlRigSequencerLibrary.get_control_rigs(seq)
            if p.control_rig.get_class().get_name() == "MetaHuman_ControlRig_C")
hier = body.control_rig.get_hierarchy()
chans = channels(body.track.get_sections()[0])
for ch in chans.values():
    for k in ch.get_keys():
        ch.remove_key(k)
for side in ("l", "r"):
    chans[f"arm_{side}_fk_ik_switch"].add_key(unreal.FrameNumber(0), True)

comp_tf = body_comp.get_world_transform()


def initial(name, type_=unreal.RigElementType.CONTROL):
    return hier.get_global_transform(key(type_, name), True)


def key_pose(pose, frame):
    body = initial("body_ctrl")
    body.translation = body.translation + pose["body"]
    key_transform(chans, hier, "body_ctrl", body, frame)

    for side in ("l", "r"):
        foot = initial(f"foot_{side}_ik_ctrl")
        foot.translation = foot.translation + pose["feet"]
        key_transform(chans, hier, f"foot_{side}_ik_ctrl", foot, frame)

        name = f"hand_{side}_ik_ctrl"
        hand = initial(name)
        wrist = initial(f"hand_{side}", unreal.RigElementType.BONE).translation
        knuckle = initial(FINGER_BONE[side], unreal.RigElementType.BONE).translation
        hand.rotation = unreal.MathLibrary.compose_rotators(hand.rotation.rotator(), turn(knuckle - wrist, FINGERS[side])).quaternion()
        hand.translation = comp_tf.inverse_transform_location(pose["hands"][side])
        key_transform(chans, hier, name, hand, frame)

        pole = initial(f"arm_{side}_pv_ik_ctrl")
        pole.translation = comp_tf.inverse_transform_location(pose["poles"][side])
        key_transform(chans, hier, f"arm_{side}_pv_ik_ctrl", pole, frame)

    head = initial("head_ctrl")
    if pose["head"] is not None:
        head.rotation = unreal.MathLibrary.compose_rotators(head.rotation.rotator(), turn(unreal.Vector(0, 1, 0), pose["head"])).quaternion()
    key_transform(chans, hier, "head_ctrl", head, frame)


key_pose(POSES["seated"], 0)
key_pose(POSES["seated"], DROOP_END)
key_pose(POSES["floor"], SLUMP_END)
seq.set_playback_end(SLUMP_END)

unreal.EditorAssetLibrary.save_asset("/Game/Prologue/LS_Droop")
unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
print(f"keyed: seated 0-{DROOP_END}, floor at {SLUMP_END}")
