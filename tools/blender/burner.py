"""An HDB void-deck joss-paper burner (Ch02, Ch20): a galvanised drum on four legs, a ring of draught holes, soot up the
top, embers glowing in the gap under a raised conical hood and its little chimney. 0.8 m across, 1.1 m high, origin
on the floor at its centre. Run: blender -b --factory-startup --python tools/blender/burner.py -- <out.gltf>"""
import bpy, sys, os
from math import radians, sin, cos, pi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
ZINC, SOOT = mat("Zinc", lin(0.66, 0.67, 0.68), 0.45, 0.85), mat("Soot", lin(0.09, 0.08, 0.08), 0.95)
EMBER, ASH = mat("Ember", (1.0, 0.32, 0.06), 0.6, 0, 6.0), mat("Ash", lin(0.3, 0.29, 0.27), 1.0)


def cyl(r, z0, z1, m, at=(0, 0), verts=40, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    return active(m)


for k in range(4):                                         # legs, and a ring tying them
    a = pi / 4 + k * pi / 2
    cyl(0.018, 0.0, 0.22, ZINC, (0.33 * cos(a), 0.33 * sin(a)), 12)
bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.012, location=(0, 0, 0.07))
active(ZINC)
cyl(0.38, 0.2, 0.72, ZINC)                                 # the drum
cyl(0.383, 0.72, 0.86, SOOT)                               # sooted where the flames lick
cyl(0.383, 0.2, 0.23, SOOT)                                # and a dark foot band
for k in range(14):                                        # draught holes round the bottom
    a = k * 2 * pi / 14
    o = cube((-0.025, -0.004, 0.27), (0.025, 0.004, 0.33), SOOT)
    o.location = (0.381 * cos(a), 0.381 * sin(a), 0)
    o.rotation_euler = (0, 0, a + pi / 2)
bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.016, location=(0, 0, 0.86))
active(ZINC)                                               # the rolled rim
cyl(0.36, 0.78, 0.8, ASH)                                  # ash bed, embers on it
cyl(0.3, 0.8, 0.83, EMBER, verts=24)
for k in range(3):                                         # stalks holding the hood up
    a = k * 2 * pi / 3
    cyl(0.012, 0.86, 0.98, ZINC, (0.36 * cos(a), 0.36 * sin(a)), 8)
cyl(0.44, 0.98, 1.06, SOOT, r2=0.1)                        # hood
cyl(0.1, 1.06, 1.1, SOOT, verts=20)                        # chimney stub
export("lsw_burner", out)
