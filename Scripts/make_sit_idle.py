"""Idle variants for story people (chapter_kit `person(..., pose=...)`), from the stock MM_Idle: the legs or arms re-aimed,
the rest keeping the idle's breathing.
  "sit"   MM_SitIdle   on a chair: thighs forward, shins down, the pelvis lowered so the heels stay on the floor.
  "floor" MM_FloorSit  down on the floor, legs out in front (Ch18: he goes down by the help point).
  "kneel" MM_Kneel     on both knees, shins back along the floor (Ch18: Maya and Leo kneel by him).
  "hold"  MM_IdleHold  standing, hands folded in front: a wake, a waiting room, a queue (not everyone arms-down).
Headless: Scripts/ue.sh py Scripts/make_sit_idle.py. Prints SIT lines (knee forward, feet on the floor) and HOLD hands."""
import math
import unreal

SRC = "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"
ML, lib, eal = unreal.MathLibrary, unreal.AnimationLibrary, unreal.EditorAssetLibrary
src = eal.load_asset(SRC)
n = lib.get_num_frames(src)


def local(bone, f):
    return lib.get_bone_pose_for_frame(src, bone, f, False)


def comp(chain, f, override=None):
    """Component transform of chain[-1] (chain from root), locals from frame f unless overridden."""
    t = unreal.Transform()
    for b in chain:
        t = ML.compose_transforms((override or {}).get(b) or local(b, f), t)
    return t


def turn(a, b):
    a, b = a.normal(), b.normal()
    axis = a.cross(b)
    if axis.length() < 1e-4:
        return unreal.Rotator(0, 0, 0)
    return ML.rotator_from_axis_and_angle(axis.normal(), math.degrees(math.acos(max(-1.0, min(1.0, a.dot(b))))))


def with_rot(t, rot):
    return unreal.Transform(t.translation, rot, t.scale3d)


def to_local(target, parent):
    return ML.compose_transforms(target, ML.invert_transform(parent))


def build(DST, THIGH, SHIN):
    """THIGH, SHIN: where the thighs and shins point, in component space (+Y forward, +Z up)."""
    anim = eal.load_asset(DST) if eal.does_asset_exist(DST) else eal.duplicate_asset(SRC, DST)
    ctrl = anim.get_editor_property("controller")

    def write(bone, keys):
        ok = ctrl.set_bone_track_keys(bone, [k.translation for k in keys], [k.rotation for k in keys], [k.scale3d for k in keys])
        if not ok:
            raise RuntimeError(f"could not key {bone}")

    # frame 0: the leg rotations (constant) and how far the pelvis drops so the feet stay on the floor
    new_rot, drop = {}, 0.0
    for s in ("l", "r"):
        hip = comp(["root", "pelvis", f"thigh_{s}"], 0)
        knee = comp(["root", "pelvis", f"thigh_{s}", f"calf_{s}"], 0)
        ankle = comp(["root", "pelvis", f"thigh_{s}", f"calf_{s}", f"foot_{s}"], 0)
        d = knee.translation - hip.translation
        want = unreal.Vector(d.normal().x * 2, THIGH.y, THIGH.z)
        th = with_rot(hip, ML.compose_rotators(hip.rotation.rotator(), turn(d, want)))
        ca = ML.compose_transforms(local(f"calf_{s}", 0), th)
        an = ML.compose_transforms(local(f"foot_{s}", 0), ca)
        ca = with_rot(ca, ML.compose_rotators(ca.rotation.rotator(), turn(an.translation - ca.translation, SHIN)))
        an = ML.compose_transforms(local(f"foot_{s}", 0), ca)
        new_rot[s] = (th.rotation.rotator(), ca.rotation.rotator())
        drop = max(drop, an.translation.z - ankle.translation.z)
        print(f"SIT {s}: knee {ca.translation - hip.translation} (want +Y), ankle {an.translation - ca.translation} (want -Z)")

    pel, th_k, ca_k = [], {"l": [], "r": []}, {"l": [], "r": []}
    for f in range(n):
        p = local("pelvis", f)
        p = unreal.Transform(p.translation - unreal.Vector(0, 0, drop), p.rotation.rotator(), p.scale3d)
        pel.append(p)
        cp = comp(["root", "pelvis"], f, {"pelvis": p})
        for s in ("l", "r"):
            t_rot, c_rot = new_rot[s]
            t0 = local(f"thigh_{s}", f)
            tl = to_local(with_rot(ML.compose_transforms(t0, cp), t_rot), cp)
            tl = unreal.Transform(t0.translation, tl.rotation.rotator(), t0.scale3d)
            ct = ML.compose_transforms(tl, cp)
            c0 = local(f"calf_{s}", f)
            cl = to_local(with_rot(ML.compose_transforms(c0, ct), c_rot), ct)
            th_k[s].append(tl)
            ca_k[s].append(unreal.Transform(c0.translation, cl.rotation.rotator(), c0.scale3d))


    write("pelvis", pel)
    for s in ("l", "r"):
        write(f"thigh_{s}", th_k[s])
        write(f"calf_{s}", ca_k[s])
    eal.save_loaded_asset(anim, only_if_is_dirty=False)
    foot = comp(["root", "pelvis", "thigh_l", "calf_l", "foot_l"], 0, {"pelvis": pel[0], "thigh_l": th_k["l"][0], "calf_l": ca_k["l"][0]})
    print(f"SIT done: {n} frames, pelvis down {drop:.1f} cm, pelvis z {comp(['root', 'pelvis'], 0, {'pelvis': pel[0]}).translation.z:.1f}, "
          f"left foot z {foot.translation.z:.1f} (stood at {comp(['root', 'pelvis', 'thigh_l', 'calf_l', 'foot_l'], 0).translation.z:.1f})")


build("/Game/Characters/Mannequins/Anims/Unarmed/MM_SitIdle", unreal.Vector(0, 1, -0.12), unreal.Vector(0, 0.15, -1))   # thighs a little down to the knee, shins down
build("/Game/Characters/Mannequins/Anims/Unarmed/MM_FloorSit", unreal.Vector(0, 1, -0.02), unreal.Vector(0, 1, -0.1))   # legs out along the floor
build("/Game/Characters/Mannequins/Anims/Unarmed/MM_Kneel", unreal.Vector(0, 0.5, -0.87), unreal.Vector(0, -1, 0.05))   # thighs 30 deg forward, shins back along the floor (Ch18: she kneels by him). Upright thighs read as standing from PlatformCam's height


SPINE = ["root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05"]


def build_arms(DST, UPPER, LOWER):
    """UPPER, LOWER: where the left upper arm and forearm point, in component space (+X her left, +Y forward, +Z up);
    the right arm mirrors them. Held still against the body's breathing, the hands where they were put."""
    anim = eal.load_asset(DST) if eal.does_asset_exist(DST) else eal.duplicate_asset(SRC, DST)
    ctrl = anim.get_editor_property("controller")
    rot, hands = {}, {}
    for s, m in (("l", 1), ("r", -1)):
        arm = SPINE + [f"clavicle_{s}"]
        up = comp(arm + [f"upperarm_{s}"], 0)
        el = comp(arm + [f"upperarm_{s}", f"lowerarm_{s}"], 0)
        u = with_rot(up, ML.compose_rotators(up.rotation.rotator(), turn(el.translation - up.translation, unreal.Vector(UPPER.x * m, UPPER.y, UPPER.z))))
        la = ML.compose_transforms(local(f"lowerarm_{s}", 0), u)
        hd = ML.compose_transforms(local(f"hand_{s}", 0), la)
        la = with_rot(la, ML.compose_rotators(la.rotation.rotator(), turn(hd.translation - la.translation, unreal.Vector(LOWER.x * m, LOWER.y, LOWER.z))))
        rot[s] = (u.rotation.rotator(), la.rotation.rotator())
        hands[s] = ML.compose_transforms(local(f"hand_{s}", 0), la).translation
    print(f"HOLD hands: left {hands['l']}, right {hands['r']}, apart {(hands['l'] - hands['r']).length():.1f} cm")
    for s in ("l", "r"):
        uk, lk = [], []
        for f in range(n):
            cp = comp(SPINE + [f"clavicle_{s}"], f)
            u0, l0 = local(f"upperarm_{s}", f), local(f"lowerarm_{s}", f)
            ul = to_local(with_rot(ML.compose_transforms(u0, cp), rot[s][0]), cp)
            ul = unreal.Transform(u0.translation, ul.rotation.rotator(), u0.scale3d)
            ut = ML.compose_transforms(ul, cp)
            ll = to_local(with_rot(ML.compose_transforms(l0, ut), rot[s][1]), ut)
            uk.append(ul)
            lk.append(unreal.Transform(l0.translation, ll.rotation.rotator(), l0.scale3d))
        for bone, keys in ((f"upperarm_{s}", uk), (f"lowerarm_{s}", lk)):
            if not ctrl.set_bone_track_keys(bone, [k.translation for k in keys], [k.rotation for k in keys], [k.scale3d for k in keys]):
                raise RuntimeError(f"could not key {bone}")
    eal.save_loaded_asset(anim, only_if_is_dirty=False)


build_arms("/Game/Characters/Mannequins/Anims/Unarmed/MM_IdleHold", unreal.Vector(0.12, 0.3, -1), unreal.Vector(-0.72, 0.68, 0.1))   # elbows in, forearms to the middle
