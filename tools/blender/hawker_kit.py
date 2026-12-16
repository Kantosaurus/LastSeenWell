"""A hawker stall's back counter (Ch06): a carbon-steel wok on its gas ring with the ladle in it, a stainless stock pot
with its lid ajar and a smaller one, stacked melamine bowls and plates, a tub of chopsticks, and squeeze bottles of
chilli, dark soy and oil. 1.4 m along the counter, 0.5 m deep; back on the wall at y=0, front facing -Y, bottom on
the counter top at z=0. Run: blender -b --factory-startup --python tools/blender/hawker_kit.py -- <out.gltf>"""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
# steel is mostly dielectric: fully metallic it reads black under night lighting, with nothing bright to reflect
STEEL, IRON = mat("Steel", lin(0.7, 0.71, 0.72), 0.3, 0.2), mat("Iron", lin(0.12, 0.11, 0.1), 0.55, 0.7)
WOK, WOOD = mat("Wok", lin(0.16, 0.14, 0.13), 0.4, 0.8), mat("Handle", lin(0.36, 0.22, 0.12), 0.6)
MEL, MEL2 = mat("Melamine", lin(0.82, 0.86, 0.8), 0.35), mat("MelamineGreen", lin(0.46, 0.66, 0.56), 0.35)
CHILLI, SOY = mat("Chilli", lin(0.72, 0.1, 0.06), 0.3), mat("Soy", lin(0.1, 0.06, 0.04), 0.2)
OIL, CAP = mat("Oil", lin(0.86, 0.66, 0.2), 0.2), mat("Cap", lin(0.9, 0.9, 0.86), 0.5)
FLAME = mat("Flame", (0.25, 0.45, 1.0), 0.5, 0, 4.0)


def cyl(r, z0, z1, m, at=(0, 0), verts=40, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    return active(m)


def bowl(r, z, m, at, depth=0.06):
    """An open bowl: a cone shell, solidified."""
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r * 0.55, radius2=r, depth=depth, end_fill_type="NOTHING",
                                    location=(*at, z + depth / 2))
    o = active(m)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness = 0.004
    return o


# the wok on its ring, left of centre
W = (-0.3, -0.26)
cyl(0.2, 0.0, 0.1, IRON, W, 24, r2=0.17)                  # burner housing
bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.012, location=(*W, 0.105))
active(FLAME)                                              # blue ring of flame
for k in range(3):                                         # pan supports
    o = cube((-0.015, -0.17, 0.1), (0.015, 0.17, 0.13), IRON)
    o.location = (*W, 0)
    o.rotation_euler = (0, 0, radians(60 * k))
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=0.3, location=(*W, 0.42))
o = active(WOK)                                            # wok: the bottom 0.11 m of a sphere, resting on the supports
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for v in o.data.vertices:
    v.select = v.co.z > -0.19
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.delete(type="VERT")
bpy.ops.object.mode_set(mode="OBJECT")
s = o.modifiers.new("s", "SOLIDIFY")
s.thickness = 0.004
o = cube((-0.012, -0.012, 0.0), (0.012, 0.012, 0.03), WOK)     # the wok's two ear handles
o.location = (W[0] - 0.245, W[1], 0.22)
o = cube((-0.012, -0.012, 0.0), (0.012, 0.012, 0.03), WOK)
o.location = (W[0] + 0.245, W[1], 0.22)
o = cyl(0.012, 0.0, 0.42, WOOD, verts=12)                  # the ladle leaning out of it
o.location = (W[0] + 0.05, W[1] - 0.02, 0.12)
o.rotation_euler = (radians(55), 0, radians(-30))
bowl(0.05, 0.13, STEEL, (W[0] - 0.04, W[1] + 0.06), 0.03)

# the stock pot, right of centre, lid ajar, and its little brother
P = (0.22, -0.24)
cyl(0.2, 0.0, 0.05, IRON, P, 24)                           # its low ring
cyl(0.19, 0.05, 0.4, STEEL, P)
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.008, location=(*P, 0.4))
active(STEEL)
o = cyl(0.195, 0.0, 0.012, STEEL)                          # lid pushed back
o.location = (P[0] + 0.05, P[1] + 0.06, 0.41)
o.rotation_euler = (radians(-8), radians(6), 0)
cyl(0.11, 0.0, 0.18, STEEL, (0.56, -0.12))
cyl(0.112, 0.18, 0.19, STEEL, (0.56, -0.12))

# bowls and plates at the far left, chopsticks and bottles along the back
for k in range(9):
    bowl(0.075, 0.025 * k, MEL2 if k % 4 == 3 else MEL, (-0.6, -0.33), 0.055)
for k in range(7):
    cyl(0.11, 0.012 * k, 0.012 * k + 0.01, MEL, (-0.6, -0.13), 32)
cyl(0.045, 0.0, 0.12, STEEL, (-0.36, -0.06), 24)           # chopstick tub
for k in range(14):
    o = cyl(0.003, 0.0, 0.24, WOOD, verts=6)
    o.location = (-0.36 + 0.025 * ((k * 7) % 5 - 2) / 2, -0.06 + 0.02 * ((k * 3) % 5 - 2) / 2, 0.14)
    o.rotation_euler = (radians(((k * 5) % 7 - 3) * 2), radians(((k * 3) % 7 - 3) * 2), 0)
for k, m in enumerate((CHILLI, SOY, OIL, CHILLI)):         # squeeze bottles
    x = -0.08 + 0.075 * k
    cyl(0.03, 0.0, 0.17, m, (x, -0.05), 20)
    cyl(0.012, 0.17, 0.21, CAP, (x, -0.05), 12, r2=0.003)
export("lsw_hawker_kit", out)
