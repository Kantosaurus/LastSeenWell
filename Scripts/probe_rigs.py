"""List the MetaHuman face/body control rig controls the droop and pose will key."""
import re
import unreal

reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_path("/Game/MetaHumans", recursive=True):
    if a.asset_class_path.asset_name == "ControlRigBlueprint" or "CtrlRig" in str(a.asset_name) or "ControlRig" in str(a.asset_name):
        print("rig asset:", a.package_name, a.asset_class_path.asset_name)

for path in ("/Game/MetaHumans/Common/Face/Face_ControlBoard_CtrlRig", "/Game/MetaHumans/Common/Common/MetaHuman_ControlRig"):
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        print("missing", path)
        continue
    bp = unreal.load_asset(path)
    hier = bp.get_hierarchy()
    names = [str(k.name) for k in hier.get_controls()]
    pick = [n for n in names if re.search(r"(_R_|_C_|body|pelvis|hand_.*ik|arm|spine|neck|head|foot.*ik|switch|pole)", n, re.I)]
    print(path, len(names), "controls; relevant:", pick[:400])
