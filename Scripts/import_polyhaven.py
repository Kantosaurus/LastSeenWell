"""Import what Scripts/fetch_polyhaven.py downloaded: glTF models to /Game/PolyHaven/Models/<id>, surface maps to
/Game/PolyHaven/Surfaces/<id>/T_<id>_B|_N|_ORM (set up for M_SurfaceTex: colour sRGB, DirectX normal, ORM as masks).
The download folder is LSW_PH in Saved/lsw_ph.txt (systemd-run drops the environment). Prints each model's size (cm). Then run Scripts/fix_polyhaven_glass.py."""
import os
import unreal

# "folder" or "folder|/Game/Dest" (a second source, e.g. assets/blender → /Game/Custom)
SRC, _, DEST = open(os.path.join(unreal.Paths.project_saved_dir(), "lsw_ph.txt")).read().strip().partition("|")
DEST = DEST or "/Game/PolyHaven"
tools = unreal.AssetToolsHelpers.get_asset_tools()


def task(filename, dest):
    t = unreal.AssetImportTask()
    t.filename, t.destination_path = filename, dest
    t.automated = t.replace_existing = t.save = True
    return t


tasks, maps = [], []
for asset in sorted(os.listdir(os.path.join(SRC, "models"))) if os.path.isdir(os.path.join(SRC, "models")) else []:
    tasks.append(task(os.path.join(SRC, "models", asset, f"{asset}.gltf"), f"{DEST}/Models/{asset}"))
for asset in sorted(os.listdir(os.path.join(SRC, "surfaces"))) if os.path.isdir(os.path.join(SRC, "surfaces")) else []:
    for f in sorted(os.listdir(os.path.join(SRC, "surfaces", asset))):
        tasks.append(task(os.path.join(SRC, "surfaces", asset, f), f"{DEST}/Surfaces/{asset}"))
        maps.append(f"{DEST}/Surfaces/{asset}/{os.path.splitext(f)[0]}")
tools.import_asset_tasks(tasks)

for path in maps:  # what M_SurfaceTex's samplers expect
    t = unreal.load_asset(path)
    if path.endswith("_N"):
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property("srgb", False)
    elif path.endswith("_ORM"):
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        t.set_editor_property("srgb", False)
    unreal.EditorAssetLibrary.save_asset(path)

reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.scan_paths_synchronous([f"{DEST}/Models"], True)
for d in reg.get_assets_by_path(f"{DEST}/Models", recursive=True):
    if str(d.asset_class_path.asset_name) != "StaticMesh":
        continue
    b = unreal.load_asset(str(d.package_name)).get_bounding_box()
    s = b.max - b.min
    unreal.log(f"PH {d.package_name} size {s.x:.0f} x {s.y:.0f} x {s.z:.0f} min {b.min.x:.0f},{b.min.y:.0f},{b.min.z:.0f}")
unreal.log(f"PH imported {len(tasks)} files")
