import unreal
world = unreal.EditorLoadingAndSavingUtils.load_map("/Game/Maps/Prologue")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in actors.get_all_level_actors():
    if a.get_actor_label() in ("MirrorReflection", "Mirror"):
        u = a.get_actor_up_vector(); f = a.get_actor_forward_vector()
        b = a.get_actor_bounds(False)
        print(f"PROBE {a.get_actor_label()} rot={a.get_actor_rotation()} up=({u.x:.2f},{u.y:.2f},{u.z:.2f}) fwd=({f.x:.2f},{f.y:.2f},{f.z:.2f}) scale={a.get_actor_scale3d()} bounds_extent={b[1]}")
c = next(a for a in actors.get_all_level_actors() if a.get_actor_label() == "MirrorReflection").get_component_by_class(unreal.PlanarReflectionComponent)
print("PROBE planar visible:", c.is_visible(), "hidden_in_game:", c.get_editor_property("hidden_in_game") if hasattr(c, "get_editor_property") else "?")
