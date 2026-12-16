"""A Farewell cradle (Ch21): a white pod 60 cm high and 1.6 m across, open in the middle where the licensee stands,
a soft cool light round the inner lip, a padded floor, a cable spine to the back (+Y). Metres.
Run: blender -b --factory-startup --python tools/blender/cradle.py -- <out.gltf>"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
SHELL, PAD = mat("Shell", (0.88, 0.89, 0.9), 0.25), mat("Pad", (0.18, 0.2, 0.23), 0.85)
GLOW, DARK = mat("Glow", (0.55, 0.8, 1.0), 0.3, 0, 6), mat("Dark", (0.03, 0.03, 0.035), 0.5)
R, r, H = 0.8, 0.56, 0.6
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R, depth=H, location=(0, 0, H / 2))
shell = active(SHELL)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r, depth=H * 2, location=(0, 0, H / 2 + 0.08))
hole = bpy.context.object
m = shell.modifiers.new("hollow", "BOOLEAN"); m.object, m.operation = hole, "DIFFERENCE"
bpy.context.view_layer.objects.active = shell
bpy.ops.object.modifier_apply(modifier="hollow")
bpy.data.objects.remove(hole)
b = shell.modifiers.new("soft", "BEVEL"); b.width, b.segments, b.limit_method = 0.04, 4, "ANGLE"
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r - 0.005, depth=0.06, location=(0, 0, 0.11))
active(PAD, 0.01)                                                        # padded floor
bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.012, minor_radius=0.012, major_segments=96, location=(0, 0, H - 0.03))
active(GLOW)                                                             # light round the inner lip
bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.002, minor_radius=0.008, major_segments=96, location=(0, 0, 0.12))
active(GLOW)                                                             # and a thin line round the base
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R - 0.03, depth=0.04, location=(0, 0, 0.02))
active(DARK)                                                             # recessed plinth
cube((-0.09, R - 0.06, 0.0), (0.09, R + 0.0, 0.42), DARK, 0.02)          # cable spine at the back
for x in (-0.05, 0.0, 0.05):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.014, depth=0.42, location=(x, R - 0.03, 0.21))
    active(PAD)
export("lsw_cradle", out)
