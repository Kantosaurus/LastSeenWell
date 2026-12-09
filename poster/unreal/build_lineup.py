"""Builds /Game/KeyArt/Lineup: the seven characters as backlit silhouettes, for the poster.

Run headless (editor commandlet):
  UnrealEditor-Cmd LastSeenWell.uproject -run=pythonscript -script=<this file> -unattended -nosplash
Then render it with render_lineup.sh. Touches only /Game/KeyArt (delete that folder to undo).
Six are the MetaHumans built by build_cast.py (BP_<Name>); Maya stands as her Echo (the Quinn mannequin).
Falls back to the mannequin (body types from Scripts/chapters) for anyone not built yet.
"""
import unreal

LEVEL = "/Game/KeyArt/Lineup"
GLOW = "/Game/KeyArt/M_KeyArtGlow"
ANIM = "/Game/Characters/Mannequins/Anims/"
MESH = "/Game/Characters/Mannequins/Meshes/"

# name, body, (x, y) on the floor in cm (camera looks down +X), yaw (0 = facing the camera), anim, time (s)
CAST = [
    ("Kessler", "quinn", (520, -430), 0,    "Unarmed/MM_Idle", 0.0),
    ("Vance",   "manny", (300, -250), 160,  "Unarmed/MM_Idle", 0.5),      # turned away
    ("Claire",  "quinn", (620, -110), 70,   "Unarmed/Walk/MF_Unarmed_Walk_Fwd", 0.35),
    ("Julian",  "manny", (150, 20),   -8,   "Unarmed/Walk/MF_Unarmed_Walk_Fwd", 0.10),   # walking toward us
    ("Rhea",    "quinn", (330, 210),  -60,  "Unarmed/Jump/MM_Land", 0.12),               # crouched, kneeling
    ("Leo",     "manny", (560, 360),  -110, "Unarmed/MM_Idle", 1.2),
    ("Maya",    "quinn", (420, 520),  -150, "Unarmed/Walk/MF_Unarmed_Walk_Fwd", 0.6),
]

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

def glow_material():
    if eal.does_asset_exist(GLOW):
        return unreal.load_asset(GLOW)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_KeyArtGlow", "/Game/KeyArt", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(1.0, 0.84, 0.66, 1.0))       # warm, like paper burning far off
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    k.set_editor_property("r", 6.0)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 0)
    mel.connect_material_expressions(c, "", mul, "A")
    mel.connect_material_expressions(k, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_asset(GLOW)
    return m

def main():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not eal.does_asset_exist(LEVEL):
        if not les.new_level(LEVEL):
            raise RuntimeError("new_level failed")
        unreal.EditorLoadingAndSavingUtils.save_current_level()
    world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)          # make it the editor world, as chapter_kit does
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for old in actors.get_all_level_actors():                            # re-runnable: start from an empty level
        if not isinstance(old, unreal.WorldSettings):
            actors.destroy_actor(old)
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    glow = glow_material()

    # glowing wall far behind them, and a dark floor reaching to it
    def box(at, scale, mat=None):
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*at))
        a.static_mesh_component.set_static_mesh(cube)
        a.set_actor_scale3d(unreal.Vector(*scale))
        if mat:
            a.static_mesh_component.set_material(0, mat)
        return a

    box((2600, 0, 400), (0.2, 260, 90), glow)            # fills the whole frame: a clean matte behind every figure


    ppv = actors.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_editor_property("unbound", True)
    s = ppv.settings
    s.set_editor_property("override_auto_exposure_method", True)
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("override_auto_exposure_bias", True)
    s.set_editor_property("auto_exposure_bias", -0.5)
    s.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True)
    s.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
    s.set_editor_property("override_vignette_intensity", True)
    s.set_editor_property("vignette_intensity", 0.0)
    ppv.set_editor_property("settings", s)

    # let the stock mannequin poses play on MetaHuman bodies (same bone names)
    manny = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin")
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    for ad in reg.get_assets_by_path("/Game/MetaHumans/Common", recursive=True):
        if str(ad.asset_name) == "metahuman_base_skel":
            skel = unreal.load_asset(str(ad.package_name))
            compat = list(skel.get_editor_property("compatible_skeletons"))
            others = [c for c in compat if c and c.get_path_name() != manny.get_path_name()]
            if len(others) + 1 != len(compat):                           # missing, or added more than once
                skel.set_editor_property("compatible_skeletons", others + [manny])
                eal.save_loaded_asset(skel)
                print("LINEUP made compatible:", ad.package_name)
    human = 0
    for name, body, (x, y), yaw, anim, t in CAST:
        rot = unreal.Rotator(yaw=180 + yaw - 90)
        bp_path = f"/Game/MetaHumans/{name}/BP_{name}"
        if name != "Maya" and eal.does_asset_exist(bp_path):
            a = actors.spawn_actor_from_class(eal.load_blueprint_class(bp_path), unreal.Vector(x, y, 0), rot)
            comps = a.get_components_by_class(unreal.SkeletalMeshComponent)
            print("LINEUP", name, "components:", [c.get_name() for c in comps])
            smc = next(c for c in comps if c.get_name() == "Body")
            human += 1
        else:
            a = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x, y, 0), rot)
            smc = a.skeletal_mesh_component
            mesh = "SKM_Quinn_Simple" if body == "quinn" else "SKM_Manny_Simple"
            smc.set_skinned_asset_and_update(unreal.load_asset(MESH + mesh))
        a.set_actor_label(name)
        a.modify()
        smc.modify()                                    # record it as an instance override, so it survives save/reload
        smc.override_animation_data(unreal.load_asset(ANIM + anim), False, False, float(t), 0.0)

    cam = actors.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(-1050, 40, 100), unreal.Rotator(pitch=2, yaw=0, roll=0))
    cam.set_actor_label("LineupCamera")
    cam.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)
    cc = cam.get_cine_camera_component()
    cc.set_editor_property("current_focal_length", 26.0)
    cc.set_editor_property("current_aperture", 16.0)

    # the default pawn spawns here, far behind the camera and out of shot
    actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-6000, 0, 200))

    world.get_world_settings().set_editor_property("default_game_mode", unreal.GameModeBase.static_class())
    unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
    # reload and check every pose survived the save
    unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() in [c[0] for c in CAST]:
            for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
                if c.get_name() in ("Body", "SkeletalMeshComponent0"):
                    print("LINEUP pose", a.get_actor_label(), c.get_editor_property("animation_data").get_editor_property("anim_to_play"))
    print("LINEUP OK", LEVEL, len(CAST), "people,", human, "MetaHumans")

main()
