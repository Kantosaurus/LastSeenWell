"""Build /Game/Maps/Title: black, the title menu (ATitleDirector) over assets/art/title_backdrop.jpg. Re-runnable."""
import unreal
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
path = "/Game/Maps/Title"
if eal.does_asset_exist(path):
    world = unreal.EditorLoadingAndSavingUtils.load_map(path)
    for a in actors.get_all_level_actors():
        actors.destroy_actor(a)
else:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(path)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
d = actors.spawn_actor_from_class(unreal.TitleDirector, unreal.Vector(0, 0, 0), unreal.Rotator())
d.set_actor_label("TitleDirector")
t = unreal.AssetImportTask()
t.filename = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "assets/art/title_backdrop.jpg"
t.destination_path, t.destination_name = "/Game/UI", "T_TitleBackdrop"
t.automated = t.replace_existing = t.save = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
tex = unreal.load_asset("/Game/UI/T_TitleBackdrop")
tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)
tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
tex.set_editor_property("never_stream", True)
eal.save_loaded_asset(tex)
d.set_editor_property("backdrop", tex)

# the Chapters page: every cooked level in play order, titled as its chapter script titles it
import glob, os, re  # noqa: E402
root = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
titles = {}
for f in glob.glob(root + "Scripts/chapters/*.py") + [root + "Scripts/dress_handbuilt.py"]:
    titles.update(re.findall(r'Chapter\("(\w+)", "([^"]+)"', open(f, encoding="utf-8").read()))
chapters, seen = [], set()
for level in re.findall(r'\+MapsToCook=\(FilePath="/Game/Maps/(\w+)"\)', open(root + "Config/DefaultGame.ini").read()):
    if level in titles:
        c = unreal.TitleChapter()
        c.level = level
        c.title = titles[level] + (" (continued)" if titles[level] in seen else "")  # NightDesk/Ch09b, Floor0814/Ch10b
        seen.add(titles[level])
        chapters.append(c)
d.set_editor_property("chapters", chapters)
print(f"TITLE chapters {len(chapters)}")
unreal.EditorLoadingAndSavingUtils.save_map(world, path)
print("TITLE built")
