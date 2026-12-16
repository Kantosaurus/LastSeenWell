"""Rhea's work bag on the kitchen table (Ch19 "Empty your bag"), metres: a navy canvas tote, a little narrower at the
top, a zipped mouth, a front pocket on -Y (UE +Y, "N") and two webbing handles. Symmetric, so its facing hardly matters.
Run: blender -b --factory-startup --python tools/blender/tote.py -- <out.gltf>"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
CANVAS, POCKET, WEB, ZIP = (mat("Canvas", (0.03, 0.045, 0.09), 0.92), mat("Pocket", (0.04, 0.055, 0.1), 0.9),
                            mat("Webbing", (0.015, 0.015, 0.018), 0.8), mat("Zip", (0.5, 0.5, 0.52), 0.35, 1.0))
W, D, H = 0.19, 0.07, 0.30                                   # half width, half depth, height
body = cube((-W, -D, 0), (W, D, H), CANVAS, 0.025)
for v in body.data.vertices:                                 # taper: the top a little narrower and slacker
    if v.co.z > H / 2:
        v.co.x *= 0.88
        v.co.y *= 0.8
cube((-0.13, -D - 0.012, 0.04), (0.13, -D + 0.005, 0.19), POCKET, 0.012)       # front pocket
cube((-W * 0.85, -0.006, H - 0.004), (W * 0.85, 0.006, H + 0.006), ZIP, 0.002)  # the zip along the mouth
for y in (-0.045, 0.045):                                    # handles: rings half sunk into the body
    bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.009, major_segments=32, minor_segments=8,
                                     location=(0, y, H - 0.01), rotation=(1.5708, 0, 0))
    active(WEB)
export("lsw_tote", out)
