"""The tear-off calendar every HDB kitchen has (Ch01, Ch09b, Ch12, Ch19): a red card with a gold header, a thick pad of
cream pages on it, today's page with its red header strip, a big black date and the small print under it. Metres,
back on the wall at y = 0, front on -Y (UE +Y, "N"), 0.26 x 0.025 x 0.38.
Run: blender -b --factory-startup --python tools/blender/calendar.py -- <out.gltf>"""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
CARD, GOLD = mat("Card", lin(0.72, 0.1, 0.08), 0.6), mat("Gold", lin(0.85, 0.65, 0.25), 0.35, 0.7)
PAPER, INK, RED, GREY = (mat("Paper", lin(0.95, 0.93, 0.87), 0.9), mat("Ink", lin(0.08, 0.07, 0.07), 0.7),
                         mat("RedInk", lin(0.8, 0.12, 0.1), 0.7), mat("Print", lin(0.55, 0.53, 0.5), 0.8))

cube((-0.13, -0.004, 0.0), (0.13, 0.0, 0.36), CARD)                 # the backing card
cube((-0.13, -0.0046, 0.30), (0.13, -0.004, 0.345), GOLD)           # its gold header
cube((-0.1, -0.024, 0.04), (0.1, -0.004, 0.27), PAPER, 0.002)       # the pad
cube((-0.1, -0.0245, 0.232), (0.1, -0.0238, 0.262), RED)            # today's red header strip
for k, w in enumerate((0.15, 0.11, 0.13)):                          # the small print
    cube((-w / 2, -0.0245, 0.06 + 0.014 * k), (w / 2, -0.0238, 0.066 + 0.014 * k), GREY)
bpy.ops.object.text_add(location=(0, -0.0242, 0.105), rotation=(radians(90), 0, 0))
t = bpy.context.object
t.data.body, t.data.size, t.data.extrude = "12", 0.11, 0.0006
t.data.align_x = "CENTER"
active(INK)
bpy.ops.mesh.primitive_torus_add(major_radius=0.008, minor_radius=0.0015, location=(0, -0.002, 0.368), rotation=(radians(90), 0, 0))
active(GOLD)                                                        # the ring it hangs by
export("lsw_calendar", out)
