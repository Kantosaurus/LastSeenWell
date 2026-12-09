"""Builds /Game/KeyArt/Group_<pass>: the supporting cast standing together, lit, for the poster.

  GROUP_PASS=beauty|matte UnrealEditor-Cmd ... -run=pythonscript -script=<this file>
beauty: warm firelight from in front and below, cool rim from behind, black void.
matte:  no lights, no bounce, glowing white wall behind -> clean silhouettes to cut them out.
Rhea is the hero (build_portrait.py), so she is not in the group; Maya is her MetaHuman (BP_Mum).
"""
import math
import os
import unreal

PASS = os.environ.get("GROUP_PASS", "beauty")
LEVEL = f"/Game/KeyArt/Group_{PASS}"
GLOW = "/Game/KeyArt/M_KeyArtGlow"
ANIM = "/Game/Characters/Mannequins/Anims/Unarmed/"
eal = unreal.EditorAssetLibrary

# name, (x depth, y across) in cm (camera looks down +X; screen-right is +Y), turn (0 = facing camera), anim, time
GROUP = [   # turn: 0 = facing the camera, positive = turned toward screen-right; scale = relative height
    ("Julian",  (0, -30),     -6, "Walk/MF_Unarmed_Walk_Fwd", 0.15, 1.04),   # front, walking toward us
    ("Leo",     (45, 75),    -42, "MM_Idle", 0.9, 1.00),                     # turned toward Julian
    ("Claire",  (150, -165),  38, "MM_Idle", 1.6, 0.95),                     # turned in toward the group
    ("Vance",   (165, 190),  -58, "MM_Idle", 0.3, 1.06),                     # the tallest, near-profile
    ("Kessler", (270, -300),  18, "MM_Idle", 2.1, 0.98),                     # nearly square to camera
    ("Maya",    (260, 330),  -45, "MM_Idle", 1.3, 0.92),                     # BP_Mum: smaller, older
]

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

    for name, (x, y), turn, anim, t, scale in GROUP:
        rot = unreal.Rotator(yaw=90 + turn)
        bp = "/Game/MetaHumans/Mum/BP_Mum" if name == "Maya" else f"/Game/MetaHumans/{name}/BP_{name}"   # Maya's MetaHuman is "Mum"
        a = actors.spawn_actor_from_class(eal.load_blueprint_class(bp), unreal.Vector(x, y, 0), rot)
        comps = a.get_components_by_class(unreal.SkeletalMeshComponent)
        smc = next(c for c in comps if c.get_name() == "Body")
        if name == "Maya":
            # her game outfit is a white tee; tint KeyArt copies of its materials so the game is untouched
            for c in comps:
                if c.get_name() in ("Body", "Face"):
                    continue
                c.modify()
                for i in range(c.get_num_materials()):
                    mi = c.get_material(i)
                    if not isinstance(mi, unreal.MaterialInstance):
                        continue
                    dst = f"/Game/KeyArt/MI_Maya_{mi.get_name()}"
                    copy = unreal.load_asset(dst) if eal.does_asset_exist(dst) else eal.duplicate_asset(mi.get_path_name().split(".")[0], dst)
                    rgb = (0.030, 0.045, 0.048) if "Shirt" in mi.get_name() else (0.016, 0.017, 0.019)   # muted teal, dark
                    for prm in ("diffuse_color_1", "diffuse_color_2", "C_color", "B_diffuse_color_1"):
                        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(copy, prm, unreal.LinearColor(*rgb, 1.0))
                    unreal.MaterialEditingLibrary.update_material_instance(copy)
                    eal.save_loaded_asset(copy)
                    c.set_material(i, copy)
        a.set_actor_label(name)
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        a.modify(); smc.modify()
        smc.override_animation_data(unreal.load_asset(ANIM + anim), False, False, float(t), 0.0)

    cam = actors.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(-560, 20, 105), unreal.Rotator(pitch=-1, yaw=0, roll=0))
    cam.set_actor_label("GroupCamera")
    cam.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)
    cc = cam.get_cine_camera_component()
    cc.set_editor_property("current_focal_length", 24.0)
    cc.set_editor_property("current_aperture", 11.0)
    fs = cc.get_editor_property("focus_settings")
    fs.set_editor_property("manual_focus_distance", 640.0)
    cc.set_editor_property("focus_settings", fs)

    ppv = actors.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_editor_property("unbound", True)
    s = ppv.settings
    opts = [("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
            ("auto_exposure_bias", -1.6 if PASS == "beauty" else 0.0),
            ("auto_exposure_apply_physical_camera_exposure", False), ("vignette_intensity", 0.0), ("bloom_intensity", 0.0)]
    if PASS == "matte":
        opts += [("dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.NONE),
                 ("reflection_method", unreal.ReflectionMethod.NONE)]
    for k, v in opts:
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    ppv.set_editor_property("settings", s)

    if PASS == "matte":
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
        spot((-330, 20, 30), (120, 20, 110), 2900, 320, 50)       # the fire: warm, low, in front of them
        spot((-300, -260, 230), (120, 0, 140), 3600, 90, 50)     # soft warm fill from above-left
        spot((620, -380, 320), (120, 0, 140), 8500, 1600, 40)     # cool rim, behind-left
        spot((620, 420, 320), (120, 0, 140), 8500, 1600, 40)      # cool rim, behind-right
    actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-6000, 0, 200))
    world.get_world_settings().set_editor_property("default_game_mode", unreal.GameModeBase.static_class())
    unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
    print("GROUP OK", LEVEL)

main()
