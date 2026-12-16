"""Run after Scripts/fix_polyhaven_glass.py. Poly Haven materials hang off glTF parents in engine plugin content
(/InterchangeAssets), which can't be saved with the Nanite usage flag, so a Nanite mesh drew them grey in cooked builds
and fix_polyhaven_glass turned Nanite off instead (dense trees and furniture at full detail: slow). This copies each
such parent chain into /Game/PolyHaven/Parents, flags the copied base materials for Nanite, reparents the instances to
the copies, and turns Nanite back on for every Poly Haven mesh whose materials are all opaque or masked.
Scripts/ue.sh py Scripts/nanite_polyhaven.py"""
import glob
import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
DEST = "/Game/PolyHaven/Parents"
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
copies = {}


def local(mat):
    """mat itself if it lives in /Game, else its copy in DEST (made once, with its parents copied the same way)."""
    path = mat.get_path_name().split(".")[0]
    if path.startswith("/Game/"):
        return mat
    if path not in copies:
        dest = f"{DEST}/{path.rsplit('/', 1)[1]}"
        copy = unreal.load_asset(dest) if eal.does_asset_exist(dest) else eal.duplicate_asset(path, dest)
        if isinstance(copy, unreal.MaterialInstanceConstant):
            parent = local(mat.get_editor_property("parent"))
            if copy.get_editor_property("parent") != parent:
                mel.set_material_instance_parent(copy, parent)
        eal.save_loaded_asset(copy, only_if_is_dirty=False)
        copies[path] = copy
    return copies[path]


def blend(mat):
    """The blend mode mat draws with: the nearest instance override, else its base material's."""
    while isinstance(mat, unreal.MaterialInstance):
        o = mat.get_editor_property("base_property_overrides")
        if o.get_editor_property("override_blend_mode"):
            return o.get_editor_property("blend_mode")
        mat = mat.get_editor_property("parent")
    return mat.get_editor_property("blend_mode")


DRAWS = (unreal.BlendMode.BLEND_OPAQUE, unreal.BlendMode.BLEND_MASKED)
flagged, on, off = set(), 0, []
for f in sorted(glob.glob(ROOT + "PolyHaven/Models/**/StaticMeshes/*.uasset", recursive=True) +
                glob.glob(ROOT + "Custom/Models/**/StaticMeshes/*.uasset", recursive=True) +   # tools/blender models too
                glob.glob(ROOT + "Fab/ApartmentKit/**/StaticMeshes/*.uasset", recursive=True)):   # its chair and cactus hang off Interchange parents too
    mesh = unreal.load_asset("/Game/" + f[len(ROOT):-len(".uasset")])
    changed, ok = False, True
    for i, s in enumerate(mesh.static_materials):
        mat = s.material_interface
        if not mat:
            continue
        if isinstance(mat, unreal.MaterialInstanceConstant):
            parent = mat.get_editor_property("parent")
            if parent and not parent.get_path_name().startswith("/Game/"):
                mel.set_material_instance_parent(mat, local(parent))
                eal.save_loaded_asset(mat, only_if_is_dirty=False)
        elif not mat.get_path_name().startswith("/Game/"):
            mesh.set_material(i, local(mat))
            mat, changed = mesh.static_materials[i].material_interface, True
        if blend(mat) not in DRAWS:
            ok = False
            continue
        base = mat.get_base_material()
        if base.get_path_name() not in flagged:
            if not base.get_editor_property("used_with_nanite"):
                base.set_editor_property("used_with_nanite", True)
                mel.recompile_material(base)
                eal.save_loaded_asset(base, only_if_is_dirty=False)
            flagged.add(base.get_path_name())
    ns = mesh.get_editor_property("nanite_settings")
    if ok and not ns.enabled:
        ns.enabled = True
        mesh.set_editor_property("nanite_settings", ns)
        changed, on = True, on + 1
    elif not ok:
        off.append(mesh.get_name())
        if ns.enabled:                        # imported with Nanite on: a translucent section would not draw
            ns.enabled = False
            mesh.set_editor_property("nanite_settings", ns)
            changed = True
    if changed:
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
print(f"NANITE on for {on} meshes; copied {len(copies)} parents; flagged {len(flagged)} bases; kept off (translucent): {off}")
