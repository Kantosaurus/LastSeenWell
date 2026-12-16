"""A 6 kg dry-powder extinguisher on its wall bracket (Ch09b, by the fire exit): red steel body with a domed top and a
black foot ring, a wrap label, chrome valve, black lever and carry handle, a pressure gauge, the hose clipped down its
side. 16 cm across, 60 cm high, front (gauge, label) to -X, the bracket behind it at +X. Origin on the floor at the
body's centre. Run: blender -b --factory-startup --python tools/blender/extinguisher.py -- <out.gltf>"""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
RED, BLACK = mat("Red", lin(0.72, 0.06, 0.05), 0.3), mat("Black", lin(0.04, 0.04, 0.04), 0.55)
CHROME, LABEL = mat("Chrome", lin(0.8, 0.8, 0.82), 0.15, 1.0), mat("Label", lin(0.9, 0.88, 0.8), 0.7)
DIAL, GREEN = mat("Dial", lin(0.95, 0.95, 0.93), 0.3), mat("Green", lin(0.1, 0.6, 0.2), 0.5)
R = 0.075


def cyl(r, z0, z1, m, at=(0, 0), verts=40, rot=None):
    kw = dict(rotation=rot) if rot else {}
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(*at, (z0 + z1) / 2), **kw)
    return active(m, 0.004)


cyl(R + 0.002, 0.0, 0.04, BLACK)                          # foot ring
cyl(R, 0.04, 0.44, RED)
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=R, location=(0, 0, 0.44))
o = active(RED)
o.scale = (1, 1, 0.55)                                    # the domed shoulder
cyl(R + 0.0015, 0.17, 0.33, LABEL)                        # the wrap label, a green band at its head
cyl(R + 0.0018, 0.30, 0.32, GREEN)
cyl(0.022, 0.47, 0.5, CHROME)                             # neck and valve
cube((-0.03, -0.022, 0.5), (0.03, 0.022, 0.53), CHROME, 0.006)
cube((-0.005, -0.016, 0.53), (0.13, 0.016, 0.545), BLACK, 0.005)   # the carry handle, back over the bracket
cube((-0.1, -0.016, 0.545), (0.02, 0.016, 0.56), BLACK, 0.005)     # the lever, up and out to the front
cube((-0.026, -0.006, 0.535), (-0.02, 0.006, 0.555), RED)          # the safety pin's tag
cyl(0.022, -0.045, -0.035, CHROME, (0, 0), rot=(0, radians(90), 0))
o = bpy.context.object
o.location = (-0.04, 0, 0.515)                            # gauge: a chrome cup, a white face
cyl(0.018, -0.002, 0.002, DIAL, (0, 0), rot=(0, radians(90), 0)).location = (-0.051, 0, 0.515)
cube((-0.0535, -0.0015, 0.515), (-0.052, 0.0015, 0.53), BLACK)    # the needle, in the green
curve = bpy.data.curves.new("hose", "CURVE")                       # the hose, from the valve down its side to a clip
curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.008, 3
sp = curve.splines.new("BEZIER")
sp.bezier_points.add(2)
for p, co in zip(sp.bezier_points, ((0.0, 0.03, 0.5), (0.0, R + 0.012, 0.38), (-0.02, R + 0.01, 0.14))):
    p.co, p.handle_left_type, p.handle_right_type = co, "AUTO", "AUTO"
o = bpy.data.objects.new("hose", curve)
bpy.context.collection.objects.link(o)
from common import keep
keep(o, BLACK)
cyl(0.012, 0.11, 0.15, BLACK, (-0.02, R + 0.01))                   # the horn on its end
cube((R - 0.01, -0.03, 0.2), (R + 0.03, 0.03, 0.46), CHROME, 0.004)   # the wall bracket behind it
cube((R + 0.02, -0.05, 0.38), (R + 0.03, 0.05, 0.46), CHROME, 0.003)
export("lsw_extinguisher", out)
