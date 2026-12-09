"""Caps the MetaHumans' baked 8K head and body textures at 4K (headless: Scripts/ue.sh py Scripts/cap_face_textures.py).
At 1080p a face never covers more than a few hundred pixels, so the 8K mip only cost package size: the four
T_Head_*/T_Body_* virtual textures were 4.6 GB of the 8.6 GB package (2026-12-09). Re-run after rebuilding a MetaHuman
(the build writes them at 8K again). Undo: set max_texture_size back to 0."""
import unreal

CAP = 4096
eal = unreal.EditorAssetLibrary
capped = 0
for path in eal.list_assets("/Game/MetaHumans", recursive=True, include_folder=False):
    name = path.rsplit("/", 1)[-1].split(".")[0]
    if not (name.startswith("T_Head_") or name.startswith("T_Body_")) or "/Common/" in path:
        continue
    tex = unreal.load_asset(path)
    if not isinstance(tex, unreal.Texture2D) or max(tex.blueprint_get_size_x(), tex.blueprint_get_size_y()) <= CAP:
        continue
    before = tex.blueprint_get_size_x()
    tex.set_editor_property("max_texture_size", CAP)
    eal.save_loaded_asset(tex, only_if_is_dirty=False)
    capped += 1
    print(f"CAP {path.split('.')[0]} {before} -> {tex.blueprint_get_size_x()}")
print(f"CAP done: {capped} textures capped at {CAP}")
