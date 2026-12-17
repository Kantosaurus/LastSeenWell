"""Import KitBash3D "City Cars - Sedan" (Envato Elements, licensed for Last Seen Well) into /Game/Envato/KB3D_Sedan:
one GLB made from its OBJ by Blender (parts kept apart, only the glass blended). chapter_kit shapes take the folder.
Prints each part's bounds and slots (the nose is where the front wheels are)."""
import os
import unreal

SRC = os.environ.get("LSW_SEDAN", os.path.expanduser("~/Downloads/KB3D_Sedan.glb"))
DEST = "/Game/Envato/KB3D_Sedan"
t = unreal.AssetImportTask()
t.filename, t.destination_path, t.automated, t.replace_existing, t.save = SRC, DEST, True, True, True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.scan_paths_synchronous([DEST], True)
for d in reg.get_assets_by_path(DEST, recursive=True):
    if str(d.asset_class_path.asset_name) != "StaticMesh":
        continue
    m = unreal.load_asset(str(d.package_name))
    b = m.get_bounding_box()
    c = (b.min + b.max) * 0.5
    unreal.log(f"SEDAN {d.asset_name} centre {c.x:.0f},{c.y:.0f},{c.z:.0f} size {b.max.x - b.min.x:.0f} x {b.max.y - b.min.y:.0f} x "
               f"{b.max.z - b.min.z:.0f} slots {[str(s.material_slot_name) for s in m.static_materials]}")

# Car paints for the street's saloons: the body's own material (mid-grey paint, lamps baked in) times a colour, as
# /Game/Chapters/Materials/MI_carpaint_<c> (chapter_kit.mat loads any MI there): "#KB3D_CEV_SedanExteriorBody=carpaint_red".
PAINT = {"silver": (1.6, 1.6, 1.65), "white": (5.0, 5.0, 5.0), "red": (4.0, 0.35, 0.3), "blue": (0.5, 1.0, 2.6), "dark": (0.35, 0.35, 0.38)}
body = None
for d in reg.get_assets_by_path(DEST, recursive=True):
    if str(d.asset_class_path.asset_name) == "StaticMesh":
        for sm in unreal.load_asset(str(d.package_name)).static_materials:
            if "SedanExteriorBody" in str(sm.material_slot_name):
                body = sm.material_interface
if body is None:
    raise RuntimeError("no SedanExteriorBody slot")
mel = unreal.MaterialEditingLibrary
vecs = [str(n) for n in mel.get_vector_parameter_names(body)]
unreal.log(f"SEDAN body {body.get_path_name()} vectors {vecs}")
key = next(n for n in vecs if "basecolor" in n.lower().replace(" ", "") and "factor" in n.lower())
tools = unreal.AssetToolsHelpers.get_asset_tools()
for c, f in PAINT.items():
    path = f"/Game/Chapters/Materials/MI_carpaint_{c}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mi = tools.create_asset(f"MI_carpaint_{c}", "/Game/Chapters/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, body)
    mel.set_material_instance_vector_parameter_value(mi, key, unreal.LinearColor(*f, 1))
    unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
unreal.log(f"SEDAN imported, paints via {key}")
