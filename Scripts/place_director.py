"""Place (or refresh) the PrologueDirector and point it at the level's camera, glass capture, phone light and droop sequence."""
import unreal

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}

director = by_label.get("PrologueDirector") or actors.spawn_actor_from_class(unreal.PrologueDirector, unreal.Vector(120, 100, 20))
director.set_actor_label("PrologueDirector")
director.set_folder_path("Camera")
director.set_editor_property("camera", by_label["ShotCamera"])
director.set_editor_property("glass_capture", by_label["GlassCapture"])
director.set_editor_property("phone_light", by_label["PhoneLight"])
seq_path = "/Game/Prologue/LS_Droop"
if unreal.EditorAssetLibrary.does_asset_exist(seq_path):
    director.set_editor_property("droop_sequence", unreal.load_asset(seq_path))

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("director placed; sequence:", director.get_editor_property("droop_sequence"))
