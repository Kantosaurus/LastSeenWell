"""Lip-sync for every voice line (design/gdd/voice.md). MetaHuman Animator's speech-to-face (CPU, offline) solves each
/Game/Voice/vo_<hash> clip into /Game/Voice/Face/fa_<hash>: an AnimSequence on the MetaHuman face skeleton carrying the
face rig's CTRL_expressions_* curves (mouth, jaw, brows, blinks; no head movement: the body owns the head). At runtime the
speaker's body animation (LSWBodyAnim) adds those curves and the face copies them into RigLogic.

Idempotent: a line that already has its face animation is skipped, so a new or re-voiced line only needs this run again.
    Scripts/ue.sh py Scripts/bake_lipsync.py
A first run of only N lines (timing): put N in Saved/bake_lipsync_limit.txt.
"""
import os
import time

import unreal

eal = unreal.EditorAssetLibrary
SKELETON = "/Game/MetaHumans/Common/Face/Face_Archetype_Skeleton"
OUT = "/Game/Voice/Face"
limit_file = os.path.join(unreal.Paths.project_saved_dir(), "bake_lipsync_limit.txt")
LIMIT = int(open(limit_file).read().strip() or 0) if os.path.exists(limit_file) else 0

clips = sorted({p.split(".")[0] for p in eal.list_assets("/Game/Voice", recursive=False, include_folder=False)
                if p.split(".")[0].rsplit("/", 1)[-1].startswith("vo_")})
todo = [c for c in clips if not eal.does_asset_exist(f"{OUT}/fa_{c.rsplit('/', 1)[-1][3:]}")]
if LIMIT:
    todo = todo[:LIMIT]
print(f"LIPSYNC {len(clips)} clips, {len(todo)} to bake")

start, done, failed = time.time(), 0, []
for path in todo:
    key = path.rsplit("/", 1)[-1][3:]
    t0 = time.time()
    wave = unreal.load_asset(path)
    perf = unreal.new_object(unreal.MetaHumanPerformance)  # transient: no Performance asset per line
    perf.set_editor_property("input_type", unreal.DataInputType.AUDIO)
    perf.set_editor_property("audio", wave)
    perf.set_editor_property("head_movement_mode", unreal.PerformanceHeadMovementMode.DISABLED)
    perf.set_editor_property("audio_driven_animation_output_controls", unreal.AudioDrivenAnimationOutputControls.FULL_FACE)
    perf.set_editor_property("generate_blinks", True)
    perf.set_blocking_processing(True)
    err = perf.start_pipeline()
    frames = perf.get_number_of_processed_frames()
    if err != unreal.StartPipelineErrorType.NONE or frames <= 0:
        failed.append(key)
        print(f"LIPSYNC FAIL vo_{key}: {err} frames={frames}")
        continue
    s = unreal.MetaHumanPerformanceExportAnimationSettings()
    s.set_editor_property("show_export_dialog", False)
    s.set_editor_property("package_path", OUT)
    s.set_editor_property("asset_name", f"fa_{key}")
    s.set_editor_property("target_skeleton_or_skeletal_mesh", unreal.load_asset(SKELETON))
    s.set_editor_property("enable_head_movement", False)
    s.set_editor_property("export_range", unreal.PerformanceExportRange.PROCESSING_RANGE)
    anim = unreal.MetaHumanPerformanceExportUtils.export_animation_sequence(perf, s)
    if not anim:
        failed.append(key)
        print(f"LIPSYNC FAIL vo_{key}: export")
        continue
    eal.save_loaded_asset(anim, False)
    done += 1
    print(f"LIPSYNC vo_{key} {wave.get_editor_property('duration'):.1f}s audio, {frames} frames, {time.time() - t0:.1f}s")

print(f"LIPSYNC done {done}, failed {len(failed)} {failed[:10]}, {time.time() - start:.0f}s")
