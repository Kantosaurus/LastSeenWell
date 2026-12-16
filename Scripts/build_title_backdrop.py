"""Build /Game/KeyArt/BG_BusStop: the Prologue's bus stop at 21:52 with nobody at it, framed for the title menu
(the shelter right of centre; the menu sits on the left). Re-runnable. Render it, then run Scripts/build_title.py:
    Scripts/ue.sh py Scripts/build_title_backdrop.py
    UnrealEditor LastSeenWell.uproject /Game/KeyArt/BG_BusStop -game -RenderOffscreen \\
        -ExecCmds="r.SetRes 3840x2160w, DisableAllScreenMessages, r.HighResScreenshotDelay 150, HighResShot 3840x2160"
    → copy the HighresScreenshot to assets/art/title_backdrop.jpg
"""
import unreal

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SRC, DST = "/Game/Maps/Prologue", "/Game/KeyArt/BG_BusStop"
GONE = ("BP_Mum_C", "BP_Walter_C", "EveningCharacter", "PrologueDirector", "EveningDirector", "AmbientCat",
        "AmbientMotion", "AmbientWalker", "CineCameraActor", "SceneCapture2D", "MirrorFollower", "Interactable")  # people, story, traffic

world = unreal.EditorLoadingAndSavingUtils.load_map(SRC)  # a fresh copy each run: never saved back to SRC
gone = [a for a in actors.get_all_level_actors()  # the bus she got off has gone, and the man
        if a.get_class().get_name() in GONE or a.get_actor_label() in ("Bus", "FoodBag", "WaitingA", "WaitingB")]
for a in gone + [c for a in gone for c in a.get_attached_actors()]:  # with what rides on them: lamps, glass, wheels
    actors.destroy_actor(a)

cam = actors.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(-2950, -2420, 110), unreal.Rotator(pitch=1, yaw=40, roll=0))
cam.set_actor_label("BackdropCamera")
cam.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)
cc = cam.get_cine_camera_component()
cc.set_editor_property("current_focal_length", 24.0)
fs = cc.get_editor_property("focus_settings")  # a copy: set it back
fs.focus_method = unreal.CameraFocusMethod.DISABLE
cc.set_editor_property("focus_settings", fs)
actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-6000, 0, 200))  # the default pawn, out of shot
world.get_world_settings().set_editor_property("default_game_mode", unreal.GameModeBase.static_class())
unreal.EditorLoadingAndSavingUtils.save_map(world, DST)
print("BACKDROP built")
