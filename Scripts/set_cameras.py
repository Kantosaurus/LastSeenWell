"""Headless: point PrologueDirector at ShotCamera (the mirror shot) and DebugCam (-PrologueDebugCam).

UnrealEditor-Cmd LastSeenWell.uproject -run=pythonscript -script=Scripts/set_cameras.py
"""
import unreal

LEVEL = "/Game/Maps/Prologue"

world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
director = by_label["PrologueDirector"]
director.set_editor_property("camera", by_label["ShotCamera"])
director.set_editor_property("debug_camera", by_label["DebugCam"])
unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
print("cameras set:", director.get_editor_property("camera").get_actor_label(),
      director.get_editor_property("debug_camera").get_actor_label())
