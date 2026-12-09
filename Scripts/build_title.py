"""Build /Game/Maps/Title: black, the title menu (ATitleDirector). Re-runnable."""
import unreal
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
path = "/Game/Maps/Title"
if eal.does_asset_exist(path):
    world = unreal.EditorLoadingAndSavingUtils.load_map(path)
    for a in actors.get_all_level_actors():
        actors.destroy_actor(a)
else:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(path)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
d = actors.spawn_actor_from_class(unreal.TitleDirector, unreal.Vector(0, 0, 0), unreal.Rotator())
d.set_actor_label("TitleDirector")
unreal.EditorLoadingAndSavingUtils.save_map(world, path)
print("TITLE built")
