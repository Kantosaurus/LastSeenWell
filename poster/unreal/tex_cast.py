"""Download texture sources for ONE cast MetaHuman per editor session (the step after rig_cast.py).

Run by tex_loop.sh: UnrealEditor LastSeenWell.uproject /Game/KeyArt/Lineup -ExecCmds="py <this file>"
Done = can_build_meta_human() turns True (rig + textures present); the character is saved and recorded
in textured.txt, then the editor quits.
"""
import os
import time
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
DONE_FILE = os.path.join(HERE, "textured.txt")
import sys; sys.path.insert(0, HERE)
from roster import NAMES as CAST  # noqa: E402
TIMEOUT_S = 10 * 60

eal = unreal.EditorAssetLibrary
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
done = set(open(DONE_FILE).read().split()) if os.path.exists(DONE_FILE) else set()
todo = [n for n in CAST if n not in done]

def finish(msg):
    unreal.log(f"TEX {msg}; quitting editor")
    unreal.SystemLibrary.quit_editor()

if not todo:
    finish("all textured")
else:
    name = todo[0]
    character = unreal.load_asset(f"/Game/Characters/{name}/{name}")
    sub.try_add_object_to_edit(character)
    if sub.can_build_meta_human(character, False):
        with open(DONE_FILE, "a") as f:
            f.write(name + "\n")
        finish(f"{name} already buildable")
    else:
        params = unreal.MetaHumanCharacterTextureRequestParams()
        unreal.log(f"TEX params: {[p for p in dir(params) if not p.startswith('_') and p not in dir(unreal.StructBase)]}")
        for prop, value in (("blocking", False), ("report_progress", True)):
            try:
                params.set_editor_property(prop, value)
            except Exception:
                pass
        sub.request_texture_sources(character, params)
        unreal.log(f"TEX requested {name}")
        start, last = time.time(), [0.0]

        def tick(_dt):
            if time.time() - last[0] < 3:
                return
            last[0] = time.time()
            if sub.can_build_meta_human(character, False):
                eal.save_loaded_asset(character)
                sub.remove_object_to_edit(character)
                with open(DONE_FILE, "a") as f:
                    f.write(name + "\n")
                unreal.unregister_slate_post_tick_callback(handle)
                finish(f"done {name}")
            elif time.time() - start > TIMEOUT_S:
                sub.can_build_meta_human(character, True)        # log why
                unreal.unregister_slate_post_tick_callback(handle)
                finish(f"failed {name}")

        handle = unreal.register_slate_post_tick_callback(tick)
