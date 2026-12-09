"""Level setup for the stroke sequence (design/quick-specs/prologue-stroke-sequence-2026-11-08.md):
movable phone and phone light (the director attaches them to her hands), the floor camera, the
black-glass capture where the phone lands, and the director's references. Headless-safe.
"""
import unreal

LEVEL = "/Game/Maps/Prologue"
# by her right hand (her right is +Y), clear of her legs; screen (-X face) up
PHONE_REST = unreal.Transform(unreal.Vector(96, 102, 0.4), unreal.Rotator(pitch=-90, yaw=25, roll=0), unreal.Vector(1, 1, 1))
# straight down over the phone: her hip on the left of frame, the bath panel at the bottom
FLOOR_CAM = (unreal.Vector(96, 102, 85), unreal.Rotator(pitch=-89.9, yaw=0, roll=0))
# from the phone, roughly up at her; the director re-aims it at her head bone before capturing
GLASS = (unreal.Vector(96, 102, 1.5), unreal.Rotator(pitch=62, yaw=-112, roll=0))
GLASS_BRIGHTNESS = 0.14

world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}

for label in ("Phone", "PhoneLight"):
    by_label[label].root_component.set_mobility(unreal.ComponentMobility.MOVABLE)

floor = by_label.get("FloorCam") or actors.spawn_actor_from_class(unreal.CineCameraActor, *FLOOR_CAM)
floor.set_actor_label("FloorCam")
floor.set_folder_path("Camera")
floor.set_actor_location_and_rotation(*FLOOR_CAM, False, True)
fc = floor.get_cine_camera_component()
fc.set_editor_property("current_focal_length", 28.0)
fc.set_editor_property("current_aperture", 4.0)
fs = fc.get_editor_property("focus_settings")
fs.set_editor_property("manual_focus_distance", 80.0)
fc.set_editor_property("focus_settings", fs)

glass = by_label["GlassCapture"]
glass.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
glass.set_actor_location_and_rotation(*GLASS, False, True)
glass.capture_component2d.set_editor_property("fov_angle", 65.0)

director = by_label["PrologueDirector"]
director.set_editor_property("mum", by_label["Mum"])
director.set_editor_property("phone", by_label["Phone"])
director.set_editor_property("phone_light", by_label["PhoneLight"])
director.set_editor_property("floor_camera", floor)
director.set_editor_property("glass_capture", glass)
director.set_editor_property("phone_rest", PHONE_REST)
director.set_editor_property("glass_brightness", GLASS_BRIGHTNESS)

unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
print("stroke level set: FloorCam, GlassCapture on the floor, phone rest", PHONE_REST.translation)
