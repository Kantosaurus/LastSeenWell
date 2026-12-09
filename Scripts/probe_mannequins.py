"""Read-only: list every actor in every map under /Game/Maps that still shows a UE5 mannequin body
(a skeletal mesh from /Game/Characters/Mannequins, or an AmbientWalker with no MetaHuman). Never saves."""
import unreal

reg = unreal.AssetRegistryHelpers.get_asset_registry()
maps = sorted(str(a.package_name) for a in reg.get_assets_by_path("/Game/Maps", recursive=True) if str(a.asset_class_path.asset_name) == "World")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
total = 0
for m in maps:
    unreal.EditorLoadingAndSavingUtils.load_map(m)
    for a in sub.get_all_level_actors():
        hit = isinstance(a, unreal.AmbientWalker) and not a.get_editor_property("meta_human_class")
        for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
            asset = c.get_skinned_asset()
            hit = hit or (asset is not None and "/Mannequins/" in asset.get_path_name())
        if hit:
            total += 1
            print(f"MANNEQUIN {m} {a.get_actor_label()} {a.get_class().get_name()} {a.get_folder_path()}")
print(f"MANNEQUIN total {total} in {len(maps)} maps")
