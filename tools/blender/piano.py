"""An upright piano (Leo's), metres, keys to the front (-Y in Blender, +Y "N" in Unreal): lacquered case, lid, music
desk, 88 keys (52 ivory, 36 black), key slip, knee board, cheeks, plinth, two brass pedals.
Run: blender -b --factory-startup --python tools/blender/piano.py -- <out.gltf>"""
import bpy, bmesh, sys

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, rgb, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


CASE, IVORY, EBONY = mat("Lacquer", (0.035, 0.018, 0.012), 0.12), mat("Ivory", (0.86, 0.83, 0.76), 0.35), mat("Ebony", (0.012, 0.012, 0.012), 0.3)
BRASS, FELT = mat("Brass", (0.78, 0.58, 0.26), 0.3, 1.0), mat("Felt", (0.35, 0.02, 0.03), 0.9)
made = []


def cube(lo, hi, material, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = [lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)]
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("p", me)
    o.data.materials.append(material)
    bpy.context.collection.objects.link(o)
    if bevel:
        m = o.modifiers.new("b", "BEVEL"); m.width, m.segments = bevel, 3
    made.append(o)
    return o


W = 0.76
cube((-W, -0.12, 0.0), (W, 0.30, 0.05), CASE, 0.006)                 # plinth
cube((-W + 0.02, -0.02, 0.05), (W - 0.02, 0.30, 1.25), CASE, 0.004)  # back and upper case
cube((-W - 0.01, -0.045, 1.25), (W + 0.01, 0.315, 1.28), CASE, 0.01)  # lid
for s in (-1, 1):                                                    # cheeks: from the floor to past the keys
    x0, x1 = sorted((s * W, s * (W - 0.045)))
    cube((x0, -0.33, 0.05), (x1, 0.30, 0.80), CASE, 0.012)
    cube((x0 - 0.005, -0.335, 0.0), (x1 + 0.005, -0.2, 0.05), CASE, 0.006)   # toe blocks
cube((-W + 0.045, -0.04, 0.83), (W - 0.045, -0.02, 1.22), CASE, 0.006)       # upper front panel
cube((-W + 0.12, -0.06, 0.92), (W - 0.12, -0.04, 1.16), CASE, 0.01)          # its raised fret panel
cube((-0.42, -0.13, 0.87), (0.42, -0.04, 0.89), CASE, 0.004)                 # music desk ledge
cube((-0.42, -0.06, 0.89), (0.42, -0.045, 1.05), CASE, 0.004)                # music desk
cube((-W + 0.045, -0.16, 0.735), (W - 0.045, -0.04, 0.80), CASE, 0.006)      # fallboard, open
cube((-W + 0.045, -0.165, 0.728), (W - 0.045, -0.155, 0.736), FELT)          # the red felt strip behind the keys
cube((-W + 0.045, -0.33, 0.62), (W - 0.045, -0.04, 0.69), CASE)              # keybed
cube((-W + 0.045, -0.345, 0.655), (W - 0.045, -0.325, 0.715), CASE, 0.004)   # key slip
cube((-W + 0.045, -0.10, 0.06), (W - 0.045, -0.08, 0.61), CASE, 0.006)      # knee board
cube((-W + 0.12, -0.115, 0.14), (W - 0.12, -0.10, 0.53), CASE, 0.01)         # its fret panel
for x in (-0.06, 0.06):                                                      # pedals
    cube((x - 0.02, -0.24, 0.05), (x + 0.02, -0.10, 0.07), BRASS, 0.005)

# keys: 52 white over 1.23 m, A0 to C8; black keys after every white except E and B (and not after the last)
n, span = 52, 1.23
kw = span / n
names = "ABCDEFG"
for i in range(n):
    x = -span / 2 + i * kw
    cube((x + 0.0006, -0.325, 0.69), (x + kw - 0.0006, -0.17, 0.712), IVORY, 0.0015)
    if names[i % 7] not in "EB" and i < n - 1:
        cube((x + kw - 0.0055, -0.255, 0.712), (x + kw + 0.0055, -0.17, 0.725), EBONY, 0.0015)

for o in made:
    o.select_set(True)
bpy.context.view_layer.objects.active = made[0]
bpy.ops.object.convert(target="MESH")
bpy.ops.object.join()
o = bpy.context.view_layer.objects.active
o.name = o.data.name = "lsw_piano"
bpy.ops.object.shade_smooth_by_angle(angle=0.6)  # curved faces smooth, hard edges kept
bpy.ops.export_scene.gltf(filepath=out, export_format="GLTF_SEPARATE", use_selection=True, export_yup=True)
print("PIANO written", out, len(o.data.polygons), "faces")
