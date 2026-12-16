"""The box of tissues on the mediation table (Ch17): a white box with a blue leaf band, the oval slot on top and one
tissue pulled up through it. Metres, base at z = 0, 0.30 x 0.25 x 0.26 (box 0.12, the tissue to 0.26).
Run: blender -b --factory-startup --python tools/blender/tissues.py -- <out.gltf>"""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
CARD, BAND, LEAF, SLOT, TISSUE = (mat("Card", lin(0.93, 0.93, 0.9), 0.6), mat("Band", lin(0.55, 0.7, 0.82), 0.6),
                                  mat("Leaf", lin(0.3, 0.48, 0.66), 0.6), mat("Slot", lin(0.2, 0.2, 0.22), 0.9),
                                  mat("Tissue", lin(0.98, 0.98, 0.96), 0.95))

cube((-0.15, -0.125, 0.0), (0.15, 0.125, 0.12), CARD, 0.004)               # the box
cube((-0.151, -0.126, 0.03), (0.151, 0.126, 0.07), BAND)                  # the printed band round the sides
for k in range(6):                                                         # leaves on the long sides
    x = -0.12 + k * 0.048
    for y in (-0.1265, 0.1255):
        cube((x, y, 0.038 + 0.01 * (k % 2)), (x + 0.022, y + 0.001, 0.058 + 0.01 * (k % 2)), LEAF)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.1, depth=0.002, location=(0, 0, 0.1205))
bpy.context.object.scale = (1.0, 0.25, 1.0)
active(SLOT)                                                               # the oval slot
for (x, z, sx, sz, ry) in ((-0.01, 0.17, 0.065, 0.1, 14), (0.035, 0.15, 0.055, 0.075, -30)):   # the tissue: two soft crumpled lobes
    bpy.ops.mesh.primitive_uv_sphere_add(segments=9, ring_count=6, radius=1.0, location=(x, 0, z), rotation=(0, radians(ry), 0))
    bpy.context.object.scale = (sx, 0.009, sz)   # a sheet, not a puff
    active(TISSUE, 0.004)
export("lsw_tissues", out)
