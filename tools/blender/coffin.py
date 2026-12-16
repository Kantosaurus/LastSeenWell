"""A casket at a void-deck wake (Ch06), metres, head end +Y: on a trestle draped in white cloth, the casket a warm
lacquered wood with a domed lid, a moulded base, three brass handles a side.
Run: blender -b --factory-startup --python tools/blender/coffin.py -- <out.gltf>"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
WOOD, CLOTH, BRASS = mat("Wood", (0.28, 0.12, 0.05), 0.25), mat("Cloth", (0.85, 0.85, 0.83), 0.9), mat("Brass", (0.8, 0.6, 0.27), 0.3, 1.0)
W, L, zt = 0.29, 0.97, 0.36            # half width, half length, trestle top
cube((-W - 0.04, -L - 0.04, zt - 0.03), (W + 0.04, L + 0.04, zt), CLOTH, 0.01)          # the cloth over the trestle top
cube((-W - 0.045, -L - 0.045, 0.02), (W + 0.045, L + 0.045, zt - 0.03), CLOTH, 0.02)     # its drape to the floor
cube((-W - 0.02, -L - 0.02, zt), (W + 0.02, L + 0.02, zt + 0.06), WOOD, 0.012)          # moulded base
cube((-W, -L, zt + 0.06), (W, L, zt + 0.36), WOOD, 0.015)                                 # body
cube((-W - 0.012, -L - 0.012, zt + 0.36), (W + 0.012, L + 0.012, zt + 0.40), WOOD, 0.01) # lid rim
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1, depth=2 * L, location=(0, 0, zt + 0.40), rotation=(1.5708, 0, 0))
lid = active(WOOD, 0.01)
lid.scale = (W, 0.09, 1)                                                                  # a low dome (x: width, y: height after the turn)
bpy.ops.object.select_all(action="DESELECT"); lid.select_set(True); bpy.context.view_layer.objects.active = lid
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
for v in lid.data.vertices:          # keep only the top half of the dome
    if v.co.z < zt + 0.40:
        v.co.z = zt + 0.40
for y in (-0.6, 0.0, 0.6):
    for s in (-1, 1):
        x0, x1 = sorted((s * W, s * (W + 0.035)))
        cube((x0, y - 0.11, zt + 0.17), (x1, y + 0.11, zt + 0.19), BRASS, 0.004)
        for dy in (-0.1, 0.09):
            cube((x0, y + dy, zt + 0.15), (x1, y + dy + 0.015, zt + 0.21), BRASS, 0.003)
export("lsw_coffin", out)
