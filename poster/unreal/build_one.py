"""Build ONE cast MetaHuman per GUI editor session (cinematic pipeline, like Scripts/build_mum.py).

Run by build_loop.sh: UnrealEditor LastSeenWell.uproject /Game/KeyArt/Lineup -ExecCmds="py <this file>"
Must run in the GUI editor: the build bakes textures with the TextureGraph engine, which a headless
commandlet never initialises ("Couldn't find baked texture ... T_Head_N_VT"). One per session because a
build costs several GB and this machine's memory guard (systemd-oomd) kills long sessions.
Done = /Game/MetaHumans/<Name>/BP_<Name> exists after the build; recorded in built.txt.
"""
import os
import time
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
DONE_FILE = os.path.join(HERE, "built.txt")
import sys; sys.path.insert(0, HERE)
from roster import NAMES as CAST  # noqa: E402
TIMEOUT_S = 15 * 60

eal = unreal.EditorAssetLibrary
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
done = set(open(DONE_FILE).read().split()) if os.path.exists(DONE_FILE) else set()
todo = [n for n in CAST if n not in done]

def finish(msg):
    unreal.log(f"BUILD {msg}; quitting editor")
    unreal.SystemLibrary.quit_editor()

if not todo:
    finish("all built")
else:
    name = todo[0]
    bp = f"/Game/MetaHumans/{name}/BP_{name}"
    character = unreal.load_asset(f"/Game/Characters/{name}/{name}")
    if not sub.is_object_added_for_editing(character):
        sub.try_add_object_to_edit(character)
    ok = sub.can_build_meta_human(character, True)
    if ok:
        params = unreal.MetaHumanCharacterEditorBuildParameters()
        params.pipeline_type = unreal.MetaHumanDefaultPipelineType.CINEMATIC
        params.absolute_build_path = "/Game/MetaHumans"
        params.common_folder_path = "/Game/MetaHumans/Common"
        params.enable_wardrobe_item_validation = False
        sub.build_meta_human(character=character, params=params)
        unreal.log(f"BUILD started {name}")
    start, last = time.time(), [0.0]

    def tick(_dt):
        if time.time() - last[0] < 5:
            return
        last[0] = time.time()
        built = eal.does_asset_exist(bp) and eal.does_asset_exist(f"/Game/MetaHumans/{name}/Face/Baked/T_Head_N_VT")
        if built or not ok or time.time() - start > TIMEOUT_S:
            unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
            if sub.is_object_added_for_editing(character):
                sub.remove_object_to_edit(character)
            unreal.unregister_slate_post_tick_callback(handle)
            if built:
                with open(DONE_FILE, "a") as f:
                    f.write(name + "\n")
                finish(f"done {name}")
            else:
                finish(f"failed {name}")

    handle = unreal.register_slate_post_tick_callback(tick)
