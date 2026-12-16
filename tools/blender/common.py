"""Shared bits for the model scripts: materials, a bevelled box, join-and-export."""
import bpy, bmesh

made = []


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    made.clear()


def mat(name, rgb, rough=0.5, metal=0.0, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if alpha < 1:   # exported as glTF BLEND: Unreal imports it translucent
        p.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    if emit:
        p.inputs["Emission Color"].default_value = (*rgb, 1)
        p.inputs["Emission Strength"].default_value = emit
    return m


def keep(o, material, bevel=0.0, segs=3):
    if material:
        o.data.materials.clear()
        o.data.materials.append(material)
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments, m.limit_method = bevel, segs, "ANGLE"
    made.append(o)
    return o


def cube(lo, hi, material, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = [lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)]
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, material, bevel)


def active(material, bevel=0.0):
    """Keep what the last bpy.ops primitive made."""
    return keep(bpy.context.object, material, bevel)


def export(name, out):
    for o in bpy.context.scene.objects:
        o.select_set(o in made)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    bpy.ops.object.shade_smooth_by_angle(angle=0.6)  # curved faces smooth, hard edges kept
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLTF_SEPARATE", use_selection=True, export_yup=True)
    print("MODEL written", name, out, len(o.data.polygons), "faces")
