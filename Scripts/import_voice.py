"""Import RawAudio/Voice/vo_*.wav into /Game/Voice (made by Scripts/voice_lines.py). Re-runnable."""
import os
import unreal

raw = os.path.join(unreal.Paths.project_dir(), "RawAudio", "Voice")
tasks = []
for f in sorted(os.listdir(raw)):
    if f.startswith("vo_") and f.endswith(".wav"):
        t = unreal.AssetImportTask()
        for k, v in (("filename", os.path.join(raw, f)), ("destination_path", "/Game/Voice"), ("automated", True), ("replace_existing", True), ("save", True)):
            t.set_editor_property(k, v)
        tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
print("VOICE imported", len(tasks))
