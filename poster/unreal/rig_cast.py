"""Rig ONE cast MetaHuman per editor session via Epic's cloud auto-rig (as Scripts/auto_rig.py did for Maya).

Run by rig_loop.sh, which relaunches the editor until every character is in rigged.txt:
  UnrealEditor LastSeenWell.uproject /Game/KeyArt/Lineup -ExecCmds="py <this file>"
One per session because each rig import costs the editor several GB and this machine has little headroom
(systemd-oomd killed longer sessions). The service also refuses parallel requests ("Busy").
"Done" = the editor logs "Auto-Rigging finished" after our request; can_build_meta_human() is not a
usable signal (it stays False after rigging). The character is then saved and recorded in rigged.txt.
"""
import os
import time
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
DONE_FILE = os.path.join(HERE, "rigged.txt")
LOG = os.path.join(unreal.Paths.project_log_dir(), "LastSeenWell.log")
PRESETS = "/MetaHumanCharacter/Optional/Presets/"
import sys; sys.path.insert(0, HERE)
from roster import ROSTER as CAST  # noqa: E402
TIMEOUT_S = 6 * 60

eal = unreal.EditorAssetLibrary
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
done = set(open(DONE_FILE).read().split()) if os.path.exists(DONE_FILE) else set()
todo = [(n, p) for n, p in CAST if n not in done]

def quit_editor(msg):
    unreal.log(f"RIG {msg}; quitting editor")
    unreal.SystemLibrary.quit_editor()

if not todo:
    quit_editor("all rigged")
else:
    name, preset = todo[0]
    dest = f"/Game/Characters/{name}/{name}"
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([PRESETS.rstrip("/")], True)
    if not eal.does_asset_exist(dest):
        eal.duplicate_asset(PRESETS + preset, dest)
        eal.save_asset(dest)
    character = unreal.load_asset(dest)
    sub.try_add_object_to_edit(character)
    log_from = os.path.getsize(LOG)
    params = unreal.MetaHumanCharacterAutoRiggingRequestParams()
    params.blocking = False
    params.report_progress = True
    params.rig_type = unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
    sub.request_auto_rigging(character, params)
    unreal.log(f"RIG requested {name}")
    start, last = time.time(), [0.0]

    def tick(_dt):
        if time.time() - last[0] < 3:
            return
        last[0] = time.time()
        with open(LOG, "rb") as f:
            f.seek(log_from)
            new = f.read().decode("utf-8", "ignore")
        if "Auto-Rigging finished" in new:
            time.sleep(2)
            eal.save_loaded_asset(character)
            sub.remove_object_to_edit(character)
            with open(DONE_FILE, "a") as f:
                f.write(name + "\n")
            unreal.unregister_slate_post_tick_callback(handle)
            quit_editor(f"done {name}")
        elif "Auto-Rigging of Face failed" in new or time.time() - start > TIMEOUT_S:
            unreal.unregister_slate_post_tick_callback(handle)
            quit_editor(f"failed {name}")

    handle = unreal.register_slate_post_tick_callback(tick)
