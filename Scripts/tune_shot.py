"""Aim the shot camera at her reflection and set lens/exposure. Re-run after tweaking the numbers below."""
import math
import unreal

CAM = unreal.Vector(32, 108, 142)
FACE = unreal.Vector(75, 70, 110)   # her eyes, seated on the rim
MIRROR_X = 236.5
FOCAL = 85.0
APERTURE = 2.8
FRAME_X = 0.38          # where her reflection sits across the frame (phone overlay is on the right)
FRAME_Y = 0.40          # and down the frame, from the top
EXPOSURE_BIAS = 7.0

# her reflection, as seen from the camera, lies where the line to her mirrored face crosses the glass
virtual = unreal.Vector(2 * MIRROR_X - FACE.x, FACE.y, FACE.z)
t = (MIRROR_X - CAM.x) / (virtual.x - CAM.x)
hit = CAM + (virtual - CAM) * t
d = hit - CAM
yaw = math.degrees(math.atan2(d.y, d.x))
pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
hfov = 2 * math.degrees(math.atan(18.0 / FOCAL))
yaw += (0.5 - FRAME_X) * hfov
vfov = 2 * math.degrees(math.atan(18.0 * 9 / 16 / FOCAL))
pitch -= (0.5 - FRAME_Y) * vfov
# depth of field reads the mirror surface's depth, not the reflected depth, so focus on the glass
focus = (hit - CAM).length()

LEVEL = "/Game/Maps/Prologue"
world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
cam = by_label["ShotCamera"]
cam.set_actor_location_and_rotation(CAM, unreal.Rotator(pitch=pitch, yaw=yaw, roll=0), False, True)
cc = cam.get_cine_camera_component()
cc.set_editor_property("current_focal_length", FOCAL)
cc.set_editor_property("current_aperture", APERTURE)
fs = cc.get_editor_property("focus_settings")
fs.set_editor_property("manual_focus_distance", focus)
cc.set_editor_property("focus_settings", fs)

ppv = by_label["Post"]
s = ppv.settings
s.set_editor_property("auto_exposure_bias", EXPOSURE_BIAS)
ppv.set_editor_property("settings", s)
unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
print(f"camera yaw {yaw:.1f} pitch {pitch:.1f} focus {focus:.0f}cm; reflection at {hit}")
