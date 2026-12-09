"""Light her face: tilt the mirror strip back into the room and add a dim ceiling light.
Also keeps a DebugCam in front of her for checking the pose/droop: the director views through it
when launched with -PrologueDebugCam. Runs in the editor or headless (UnrealEditor-Cmd -run=pythonscript)."""
import unreal

LEVEL = "/Game/Maps/Prologue"
world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}

strip = by_label["MirrorStrip"]
strip.set_actor_location_and_rotation(unreal.Vector(231, 70, 178), unreal.Rotator(pitch=-25, yaw=180, roll=0), False, True)
c = strip.rect_light_component
c.set_editor_property("intensity", 14.0)
c.set_editor_property("barn_door_angle", 88.0)

ceiling = by_label.get("CeilingLight") or actors.spawn_actor_from_class(unreal.RectLight, unreal.Vector(130, 100, 236), unreal.Rotator(pitch=-90, yaw=0, roll=0))
ceiling.set_actor_label("CeilingLight")
ceiling.set_folder_path("Lighting")
c = ceiling.rect_light_component
c.set_editor_property("source_width", 30.0)
c.set_editor_property("source_height", 30.0)
c.set_editor_property("intensity", 4.0)
c.set_editor_property("use_temperature", True)
c.set_editor_property("temperature", 3600.0)

# the phone in her hands at chest height, screen tilted up at her face (eyes ~112 cm)
by_label["Phone"].set_actor_location_and_rotation(unreal.Vector(95, 70, 85), unreal.Rotator(pitch=-40, yaw=0, roll=0), False, True)
by_label["PhoneLight"].set_actor_location_and_rotation(unreal.Vector(93, 70, 88), unreal.Rotator(pitch=54, yaw=180, roll=0), False, True)
# the black glass sees her face from the phone, not the ceiling above her
glass = by_label["GlassCapture"]
glass.set_actor_location_and_rotation(unreal.Vector(96, 70, 96), unreal.Rotator(pitch=37, yaw=180, roll=0), False, True)
glass.capture_component2d.set_editor_property("fov_angle", 60.0)
s = by_label["Post"].settings
s.set_editor_property("auto_exposure_bias", 8.0)
by_label["Post"].set_editor_property("settings", s)

dbg = by_label.get("DebugCam") or actors.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(150, 100, 112), unreal.Rotator(pitch=0, yaw=-155, roll=0))
dbg.set_actor_location_and_rotation(unreal.Vector(128, 90, 101), unreal.Rotator(pitch=6, yaw=-150, roll=0), False, True)
dbg.set_actor_label("DebugCam")
dbg.set_folder_path("Camera")
dbg.get_cine_camera_component().set_editor_property("current_focal_length", 50.0)
dbg.get_cine_camera_component().set_editor_property("current_aperture", 8.0)  # deep focus; also sets exposure
fs = dbg.get_cine_camera_component().get_editor_property("focus_settings")
fs.set_editor_property("manual_focus_distance", 57.0)  # camera to her face
dbg.get_cine_camera_component().set_editor_property("focus_settings", fs)

director = by_label["PrologueDirector"]
director.set_editor_property("camera", by_label["ShotCamera"])
director.set_editor_property("debug_camera", dbg)
unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
print("relit; cameras: ShotCamera, DebugCam (-PrologueDebugCam)")
