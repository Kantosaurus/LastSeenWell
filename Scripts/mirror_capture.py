"""Make the bathroom mirror a scene-capture mirror (the planar reflection never rendered here:
with Lumen reflections off the glass went flat grey, so all we ever saw was Lumen's soft fallback).

A SceneCapture2D sits at ShotCamera's reflection across the mirror plane, clipped at that plane,
and renders into RT_Mirror. The mirror's unlit material samples it at the flipped screen UV, which
lines up exactly because ShotCamera never moves. Re-run after moving ShotCamera (tune_shot.py).
"""
import math
import unreal

LEVEL = "/Game/Maps/Prologue"
DIR = "/Game/Prologue"
MIRROR_X = 236.5        # the glass's front face
RT_SIZE = (1920, 1080)   # ShotCamera is 16:9; at 1280 x 720 the mirror was upscaled 1.5x at 1080p and her face read smeared

tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# --- render target ---
rt_path = f"{DIR}/RT_Mirror"
rt = unreal.load_asset(rt_path) if eal.does_asset_exist(rt_path) else tools.create_asset(
    "RT_Mirror", DIR, unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
rt.set_editor_property("size_x", RT_SIZE[0])
rt.set_editor_property("size_y", RT_SIZE[1])
rt.set_editor_property("render_target_format", unreal.TextureRenderTargetFormat.RTF_RGBA16F)
eal.save_asset(rt_path)

# --- material: unlit, samples the capture at the mirrored screen position ---
mat_path = f"{DIR}/Materials/M_MirrorCapture"
if not eal.does_asset_exist(mat_path):
    mat = tools.create_asset("M_MirrorCapture", f"{DIR}/Materials", unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    sp = mel.create_material_expression(mat, unreal.MaterialExpressionScreenPosition, -700, 0)
    tex = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObjectParameter, -700, 150)
    tex.set_editor_property("parameter_name", "Capture")
    tex.set_editor_property("texture", rt)
    gain = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -700, 300)
    gain.set_editor_property("parameter_name", "Brightness")
    gain.set_editor_property("default_value", 0.9)  # glass loses a little light
    custom = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, -350, 0)
    custom.set_editor_property("code",
        "float2 uv = float2(1.0 - SP.x, SP.y);\n"
        "return Texture2DSample(Tex, TexSampler, uv).rgb * B;")
    custom.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs = []
    for n in ("SP", "Tex", "B"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        inputs.append(ci)
    custom.set_editor_property("inputs", inputs)
    mel.connect_material_expressions(sp, "ViewportUV", custom, "SP")
    mel.connect_material_expressions(tex, "", custom, "Tex")
    mel.connect_material_expressions(gain, "", custom, "B")
    mel.connect_material_property(custom, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    eal.save_asset(mat_path)
mat = unreal.load_asset(mat_path)

# --- level: capture at ShotCamera's reflection ---
world = unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}

cam = by_label["ShotCamera"]
cc = cam.get_cine_camera_component()
loc, rot = cam.get_actor_location(), cam.get_actor_rotation()
sensor_w = cc.get_editor_property("filmback").get_editor_property("sensor_width")
hfov = 2 * math.degrees(math.atan(sensor_w / 2 / cc.get_editor_property("current_focal_length")))

mirror_loc = unreal.Vector(2 * MIRROR_X - loc.x, loc.y, loc.z)
mirror_rot = unreal.Rotator(pitch=rot.pitch, yaw=180.0 - rot.yaw, roll=0)
cap = by_label.get("MirrorCapture") or actors.spawn_actor_from_class(unreal.SceneCapture2D, mirror_loc, mirror_rot)
cap.set_actor_label("MirrorCapture")
cap.set_folder_path("Bathroom")
cap.set_actor_location_and_rotation(mirror_loc, mirror_rot, False, True)
c = cap.capture_component2d
c.set_editor_property("texture_target", rt)
c.set_editor_property("fov_angle", hfov)
c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_SCENE_COLOR_HDR)
c.set_editor_property("capture_every_frame", True)   # the droop has to show as she types
c.set_editor_property("enable_clip_plane", True)     # keep only the room side of the glass
c.set_editor_property("clip_plane_base", unreal.Vector(MIRROR_X, 70, 135))
c.set_editor_property("clip_plane_normal", unreal.Vector(-1, 0, 0))

by_label["Mirror"].static_mesh_component.set_material(0, mat)
if "MirrorReflection" in by_label:
    actors.destroy_actor(by_label["MirrorReflection"])

unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
print(f"mirror capture at {mirror_loc} yaw {mirror_rot.yaw:.1f} pitch {mirror_rot.pitch:.1f} hfov {hfov:.1f}")
