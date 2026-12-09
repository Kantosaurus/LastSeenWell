"""Builds /Game/KeyArt/Portrait_<Name>_<pass>: one cast MetaHuman, 3/4 profile facing screen-left, for the hero.

  PORTRAIT_NAME=Julian PORTRAIT_PASS=beauty UnrealEditor-Cmd ... -run=pythonscript -script=<this file>
pass=beauty: warm key from the front-left, cool rim from behind, black void behind her/him.
pass=matte:  no lights, glowing white wall behind -> a dark silhouette = the cut-out matte.
Same actor, pose and camera in both, so the two renders line up pixel for pixel.
"""
import math
import os
import unreal

NAME = os.environ.get("PORTRAIT_NAME", "Julian")
PASS = os.environ.get("PORTRAIT_PASS", "beauty")
LEVEL = f"/Game/KeyArt/Portrait_{NAME}_{PASS}"
GLOW = "/Game/KeyArt/M_KeyArtGlow"
eal = unreal.EditorAssetLibrary

def main():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not eal.does_asset_exist(LEVEL):
        if not les.new_level(LEVEL):
            raise RuntimeError("new_level failed")
        unreal.EditorLoadingAndSavingUtils.save_current_level()
    world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for old in actors.get_all_level_actors():
        if not isinstance(old, unreal.WorldSettings):
            actors.destroy_actor(old)

    # the character: facing screen-left and a little toward camera (camera looks down +X, screen-right is +Y)
    person = actors.spawn_actor_from_class(eal.load_blueprint_class(f"/Game/MetaHumans/{NAME}/BP_{NAME}"),
                                           unreal.Vector(0, 0, 0), unreal.Rotator(yaw=125))
    person.set_actor_label(NAME)
    body = next(c for c in person.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Body")
    person.modify(); body.modify()
    body.override_animation_data(unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"), False, False, 0.4, 0.0)

    eye = {"Rhea": 140, "Kessler": 142, "Claire": 142}.get(NAME, 152)        # camera height ~ chin height
    cam = actors.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(-150, 18, eye), unreal.Rotator(pitch=1, yaw=-7, roll=0))
    cam.set_actor_label("PortraitCamera")
    cam.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)
    cc = cam.get_cine_camera_component()
    fb = cc.get_editor_property("filmback")
    fb.set_editor_property("sensor_width", 20.25)                 # 9:16, matching the 2160x3840 render
    fb.set_editor_property("sensor_height", 36.0)
    cc.set_editor_property("filmback", fb)
    cc.set_editor_property("current_focal_length", 50.0)
    cc.set_editor_property("current_aperture", 8.0)
    fs = cc.get_editor_property("focus_settings")
    fs.set_editor_property("manual_focus_distance", 150.0)
    cc.set_editor_property("focus_settings", fs)

    ppv = actors.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_editor_property("unbound", True)
    s = ppv.settings
    for k, v in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL), ("auto_exposure_bias", -1.6 if PASS == "beauty" else 0.0),
                 ("auto_exposure_apply_physical_camera_exposure", False), ("vignette_intensity", 0.0),
                 ("bloom_intensity", 0.0)) + ((
                 ("dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.NONE),
                 ("reflection_method", unreal.ReflectionMethod.NONE)) if PASS == "matte" else ()):   # no bounce: a clean black silhouette
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    ppv.set_editor_property("settings", s)

    if PASS == "matte":
        cube = unreal.load_asset("/Engine/BasicShapes/Cube")
        wall = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(900, 0, 150))
        wall.static_mesh_component.set_static_mesh(cube)
        wall.set_actor_scale3d(unreal.Vector(0.2, 60, 40))
        wall.static_mesh_component.set_material(0, unreal.load_asset(GLOW))
    else:
        def spot(at, look, kelvin, intensity, cone):
            d = unreal.Vector(look[0] - at[0], look[1] - at[1], look[2] - at[2])
            yaw = math.degrees(math.atan2(d.y, d.x)); pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
            l = actors.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*at), unreal.Rotator(pitch=pitch, yaw=yaw, roll=0))
            c = l.get_component_by_class(unreal.SpotLightComponent)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", kelvin)
            c.set_editor_property("intensity", intensity)
            c.set_editor_property("outer_cone_angle", cone)
            c.set_editor_property("attenuation_radius", 1500.0)
            return l
        spot((-120, -130, 190), (0, 0, 150), 3200, 260, 26)     # key: warm, front-left, above (firelight)
        spot((140, 120, 190), (0, 0, 150), 8500, 900, 26)      # rim: cool, behind-right
        spot((-150, 60, 90), (0, 0, 140), 7000, 50, 45)         # faint cool fill from below-right
    actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-6000, 0, 200))
    world.get_world_settings().set_editor_property("default_game_mode", unreal.GameModeBase.static_class())
    unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
    print("PORTRAIT OK", LEVEL)

main()
