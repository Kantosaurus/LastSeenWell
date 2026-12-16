"""Deletes cached chapter material instances whose definition changed in chapter_kit.MATERIALS / TEXTURED, so the next
chapter build makes them again (chapter_kit._Builder.mat reuses an existing MI_<name>). Names are edited below per change.
    Scripts/ue.sh py Scripts/refresh_materials.py   then   Scripts/build_all.sh"""
import unreal

STALE = ["white"]  # 2026-12-09: white walls and ceilings became painted plaster (TEXTURED["white"])
for name in STALE:
    path = f"/Game/Chapters/Materials/MI_{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        print(f"MATERIAL refresh {path}: {unreal.EditorAssetLibrary.delete_asset(path)}")
