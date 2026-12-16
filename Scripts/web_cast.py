"""Builds /Game/KeyArt/WebCast_beauty and /Game/KeyArt/WebCast_matte: Rhea, Julian and Vance standing, dressed as in
the game, for the website's "Welcome to Jacinto" section. Adapted from the poster's unreal/build_group.py.

  Scripts/ue.sh py Scripts/web_cast.py          builds both maps
  then render each with HighResShot 3840x2160 (-game -RenderOffscreen) and cut out with website/tools/cast_cutout.py
beauty: warm key from front-left, cool rims from behind, black void.
matte:  no lights, no bounce, glowing white wall behind -> clean silhouettes.
"""
import math
import unreal

ANIM = "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"
GLOW = "/Game/KeyArt/M_KeyArtGlow"
eal = unreal.EditorAssetLibrary

# name, (x depth, y across) in cm (camera looks down +X; screen-right is +Y), turn (0 = facing camera,
# positive = turned toward screen-right), idle time. Left to right with clear gaps so each cuts out on its own.
CAST = [
    ("Julian", (20, -165), 22, 0.4),
    ("Rhea",   (-30, 0),   -6, 1.3),
    ("Vance",  (30, 170), -28, 2.2),
]


def build(pass_name):
    level = f"/Game/KeyArt/WebCast_{pass_name}"
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not eal.does_asset_exist(level):
        if not les.new_level(level):
            raise RuntimeError("new_level failed")
        unreal.EditorLoadingAndSavingUtils.save_current_level()
    world = unreal.EditorLoadingAndSavingUtils.load_map(level)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for old in actors.get_all_level_actors():
        if not isinstance(old, unreal.WorldSettings):
            actors.destroy_actor(old)

    idle = unreal.load_asset(ANIM)
    for name, (x, y), turn, t in CAST:
        a = actors.spawn_actor_from_class(eal.load_blueprint_class(f"/Game/MetaHumans/{name}/BP_{name}"),
                                          unreal.Vector(x, y, 0), unreal.Rotator(yaw=90 + turn))
        a.set_actor_label(name)
        smc = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Body")
        a.modify(); smc.modify()
        smc.override_animation_data(idle, False, False, float(t), 0.0)

    cam = actors.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(-820, 0, 100), unreal.Rotator(pitch=0, yaw=0, roll=0))
    cam.set_actor_label("WebCastCamera")
    cam.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)
    cc = cam.get_cine_camera_component()
    cc.set_editor_property("current_focal_length", 35.0)
    cc.set_editor_property("current_aperture", 11.0)
    fs = cc.get_editor_property("focus_settings")
    fs.set_editor_property("manual_focus_distance", 820.0)
    cc.set_editor_property("focus_settings", fs)

    ppv = actors.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_editor_property("unbound", True)
    s = ppv.settings
    opts = [("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
            ("auto_exposure_bias", -1.4 if pass_name == "beauty" else 0.0),
            ("auto_exposure_apply_physical_camera_exposure", False), ("vignette_intensity", 0.0), ("bloom_intensity", 0.0)]
    if pass_name == "matte":
        opts += [("dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.NONE),
                 ("reflection_method", unreal.ReflectionMethod.NONE)]
    for k, v in opts:
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    ppv.set_editor_property("settings", s)

    if pass_name == "matte":
        wall = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(1200, 0, 300))
        wall.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        wall.set_actor_scale3d(unreal.Vector(0.2, 200, 60))
        wall.static_mesh_component.set_material(0, unreal.load_asset(GLOW))
    else:
        def spot(at, look, kelvin, intensity, cone):
            d = [look[i] - at[i] for i in range(3)]
            yaw = math.degrees(math.atan2(d[1], d[0])); pitch = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
            l = actors.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*at), unreal.Rotator(pitch=pitch, yaw=yaw, roll=0))
            c = l.get_component_by_class(unreal.SpotLightComponent)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", kelvin)
            c.set_editor_property("intensity", intensity)
            c.set_editor_property("outer_cone_angle", cone)
            c.set_editor_property("attenuation_radius", 3000.0)
        spot((-360, -300, 210), (0, 0, 140), 3000, 300, 55)      # warm key, front-left, a little above eye line
        spot((-380, 320, 60), (0, 0, 120), 4600, 70, 55)         # soft fill, front-right and low
        spot((560, -400, 320), (0, 0, 140), 8500, 1500, 40)      # cool rim, behind-left
        spot((560, 420, 320), (0, 0, 140), 8500, 1500, 40)       # cool rim, behind-right
    actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-6000, 0, 200))
    world.get_world_settings().set_editor_property("default_game_mode", unreal.GameModeBase.static_class())
    unreal.EditorLoadingAndSavingUtils.save_map(world, level)
    print("WEBCAST OK", level)


for p in ("beauty", "matte"):
    build(p)
