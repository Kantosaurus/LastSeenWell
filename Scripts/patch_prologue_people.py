"""One-off: the built Prologue's man by the wall becomes a MetaHuman (Walter) in the mannequin's place.
build_evening.py does the same on a rebuild, but the Prologue has later patches, so it is not rebuilt."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal  # noqa: E402
from chapter_kit import spawn_cast  # noqa: E402

unreal.EditorLoadingAndSavingUtils.load_map("/Game/Maps/Prologue")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
old = next(a for a in sub.get_all_level_actors() if a.get_actor_label() == "HomelessMan")
if isinstance(old, unreal.SkeletalMeshActor):
    loc, rot, folder = old.get_actor_location(), old.get_actor_rotation(), old.get_folder_path()
    sub.destroy_actor(old)
    man = spawn_cast(sub, "Walter", "HomelessMan", loc, rot, unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"))
    man.set_actor_label("HomelessMan")
    man.set_folder_path(folder)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print("PATCHED HomelessMan -> Walter")
else:
    print("PATCHED nothing: HomelessMan is already", old.get_class().get_name())
