"""Import Vuena's "14 Free Apartment Furniture and Decor Props" (CC0, Fab) from its GLB files into /Game/Fab/ApartmentKit.
LSW_KIT points at the extracted zip's GLB folder. Prints the size of every mesh in it and in the two Fab UE packs so sets_* can fit them to props."""
import os
import unreal

SRC = os.environ.get("LSW_KIT", "/tmp/claude-1000/s/718571098834/scratchpad/dl_vuena/ApartmentInteriorKit-FREE-Sample/GLB")
DEST = "/Game/Fab/ApartmentKit"

tasks = []
for root, _, files in os.walk(SRC):
    for f in sorted(files):
        if not f.endswith(".glb"):
            continue
        t = unreal.AssetImportTask()
        t.filename = os.path.join(root, f)
        t.destination_path = f"{DEST}/{os.path.basename(root)}"
        t.automated = True
        t.replace_existing = True
        t.save = True
        tasks.append(t)
if not tasks:
    raise RuntimeError(f"no .glb under {SRC}")
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

reg = unreal.AssetRegistryHelpers.get_asset_registry()
ROOTS = [DEST, "/Game/FreeFurniturePack", "/Game/JapaneseFurniture_Modern"]
reg.scan_paths_synchronous(ROOTS, True)  # a headless run has not scanned folders added since the last editor session
for d in [d for root in ROOTS for d in reg.get_assets_by_path(root, recursive=True)]:
    if str(d.asset_class_path.asset_name) != "StaticMesh":
        continue
    m = unreal.load_asset(str(d.package_name))
    b = m.get_bounding_box()
    s = b.max - b.min
    unreal.log(f"KIT {d.package_name} size {s.x:.0f} x {s.y:.0f} x {s.z:.0f} min {b.min.x:.0f},{b.min.y:.0f},{b.min.z:.0f}")
unreal.log(f"KIT imported {len(tasks)} files")
