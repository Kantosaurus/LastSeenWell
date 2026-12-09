"""Lists each cast MetaHuman's components (for chapter_kit's cast swap). Read-only: spawns into Title, never saves.
    Scripts/ue.sh py Scripts/probe_cast.py
"""
import unreal
eal = unreal.EditorAssetLibrary
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Maps/Title")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for name in ("Rhea", "Julian", "Leo", "Vance", "Kessler", "Claire", "Mum"):
    a = actors.spawn_actor_from_class(eal.load_blueprint_class(f"/Game/MetaHumans/{name}/BP_{name}"), unreal.Vector(0, 0, 0), unreal.Rotator())
    print(f"CAST {name}: {a.get_class().get_name()}")
    for c in a.get_components_by_class(unreal.ActorComponent):
        extra = ""
        if isinstance(c, unreal.SkinnedMeshComponent):
            m = c.get_skinned_asset()
            extra = f" mesh={m.get_name() if m else None}"
            if isinstance(c, unreal.SkeletalMeshComponent):
                ac = c.get_editor_property("anim_class")
                extra += f" anim={ac.get_name() if ac else None} mode={c.get_editor_property('animation_mode')}"
                if m:
                    extra += f" skel={m.get_editor_property('skeleton').get_path_name()}"
        print(f"CAST   {c.get_class().get_name()} {c.get_name()}{extra}")
    actors.destroy_actor(a)
