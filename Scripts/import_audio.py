"""Import RawAudio/*.wav into /Game/Audio (room tones and the score loop). Re-runnable. Run Scripts/make_audio.py first.

mus_*.wav are the score (design/gdd/audio.md Rule 3, revised 2026-11-09): Envato Elements piano pieces,
loudness-matched to -23 LUFS; MUSIC_LEVEL is how loud each sits under the room (docs/third-party-assets.md)."""
import os
import unreal

MUSIC_LEVEL = {"mus_title": 0.6, "mus_julian": 0.32, "mus_vance": 0.32, "mus_rhea": 0.32}

raw = os.path.join(unreal.Paths.project_dir(), "RawAudio")
tasks = []
for f in sorted(os.listdir(raw)):
    if f.endswith(".wav"):
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", os.path.join(raw, f))
        t.set_editor_property("destination_path", "/Game/Audio")
        t.set_editor_property("automated", True)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("save", True)
        tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for t in tasks:
    name = os.path.splitext(os.path.basename(t.get_editor_property("filename")))[0]
    a = unreal.load_asset(f"/Game/Audio/{name}")
    if a and name.startswith(("amb_", "mus_")):
        a.set_editor_property("looping", True)
        if name in MUSIC_LEVEL:
            a.set_editor_property("volume", MUSIC_LEVEL[name])
            # the score rides the curtain down to silence and back; it must keep its place, not restart
            a.set_editor_property("virtualization_mode", unreal.VirtualizationMode.PLAY_WHEN_SILENT)
        unreal.EditorAssetLibrary.save_loaded_asset(a)
print("AUDIO imported", len(tasks))
