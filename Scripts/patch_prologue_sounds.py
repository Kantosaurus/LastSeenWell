"""One-off: give the built Prologue map the new sounds (build_evening.py now sets them on a rebuild)."""
import unreal
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Maps/Prologue")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
want = {"GiveFood": "sfx_give_bag", "CatBowl": "sfx_feed"}
done = []
for a in sub.get_all_level_actors():
    label = a.get_actor_label()
    if label in want:
        a.set_editor_property("use_sound", unreal.load_asset(f"/Game/Audio/{want[label]}")); done.append(label)
    elif label == "StreetSound":
        a.get_component_by_class(unreal.AudioComponent).set_sound(unreal.load_asset("/Game/Audio/amb_street_night")); done.append(label)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("PATCHED", sorted(done))
