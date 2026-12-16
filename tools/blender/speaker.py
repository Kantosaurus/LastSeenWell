"""A getai PA stack (Ch20): an 18-inch sub with a 15-inch-and-horn top box on it, black carpeted ply, steel corners,
side handles, the cones bare behind a lip. 0.56 m wide, 0.5 m deep, 1.3 m high, facing -X (the audience), origin on the
floor at its centre. Run: blender -b --factory-startup --python tools/blender/speaker.py -- <out.gltf>"""
import bpy, bmesh, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
BODY, CONE = mat("Carpet", lin(0.07, 0.07, 0.075), 0.95), mat("Cone", lin(0.05, 0.05, 0.05), 0.75)
STEEL, RUBBER = mat("Steel", lin(0.62, 0.63, 0.64), 0.35, 0.9), mat("Rubber", lin(0.03, 0.03, 0.03), 0.6)
CAP, BADGE = mat("Cap", lin(0.12, 0.12, 0.13), 0.4, 0.3), mat("Badge", lin(0.8, 0.8, 0.82), 0.25, 1.0)
W, D, F = 0.28, 0.25, -0.25                    # half width, half depth, the front face at x = F


def inward(o):
    """A cone or horn seen from its open end: no caps, its faces turned to the inside."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def driver(r, y, z, depth=0.08):
    """A bare cone in the baffle hole: the cone, its rubber surround, the dust cap."""
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r * 0.3, radius2=r, depth=depth, end_fill_type="NOTHING",
                                    location=(F + 0.03 + depth / 2, y, z), rotation=(0, radians(-90), 0))
    inward(active(CONE))
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.012, major_segments=48, minor_segments=8,
                                     location=(F + 0.035, y, z), rotation=(0, radians(90), 0))
    active(RUBBER)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r * 0.22, location=(F + 0.03 + depth * 0.75, y, z))
    o = active(CAP)
    o.scale = (0.35, 1, 1)


def cab(z0, z1, holes):
    """One box: the carcass set back behind a 3 cm lip and a baffle cut for its drivers, steel corners, a handle each side."""
    cube((F + 0.16, -W, z0), (D, W, z1), BODY, 0.006)
    for y0, y1, a, b in ((-W, -W + 0.035, z0, z1), (W - 0.035, W, z0, z1), (-W, W, z0, z0 + 0.035), (-W, W, z1 - 0.035, z1)):
        cube((F, y0, a), (F + 0.16, y1, b), BODY, 0.004)
    baffle = cube((F + 0.015, -W + 0.03, z0 + 0.03), (F + 0.035, W - 0.03, z1 - 0.03), BODY)
    for cut in holes:                                     # cutters stay out of the export
        cut.display_type = "WIRE"
        m = baffle.modifiers.new("hole", "BOOLEAN")
        m.operation, m.object = "DIFFERENCE", cut
    for x in (F - 0.004, D - 0.05):
        for y in (-W - 0.004, W - 0.046):
            for z in (z0 - 0.004, z1 - 0.046):
                cube((x, y, z), (x + 0.054, y + 0.05, z + 0.05), STEEL, 0.008)
    for y in (-W - 0.003, W - 0.012):
        cube((-0.06, y, (z0 + z1) / 2 + 0.08), (0.08, y + 0.015, (z0 + z1) / 2 + 0.12), STEEL, 0.004)


def hole(r, z, square=False):
    if square:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(F + 0.025, 0, z), scale=(0.1, r * 2, r * 2))
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=0.1, location=(F + 0.025, 0, z), rotation=(0, radians(90), 0))
    return bpy.context.object


cab(0.025, 0.645, [hole(0.2, 0.335)])                     # the sub
driver(0.21, 0, 0.335)
cab(0.655, 1.3, [hole(0.17, 0.87), hole(0.105, 1.15, True)])   # the top: a 15 under a horn
driver(0.18, 0, 0.87)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.04, radius2=0.15, depth=0.12, end_fill_type="NOTHING", location=(F + 0.09, 0, 1.15))
o = inward(active(RUBBER))
o.rotation_mode = "ZYX"
o.rotation_euler = (0, radians(-90), radians(45))         # square, its mouth to the front
cube((F + 0.15, -0.05, 1.10), (F + 0.16, 0.05, 1.20), RUBBER)   # the throat
cube((F - 0.002, W - 0.14, 1.235), (F, W - 0.05, 1.255), BADGE)  # a maker's plate, no name
for y in (-W + 0.03, W - 0.08):                           # rubber feet
    for x in (F + 0.04, D - 0.09):
        cube((x, y, 0), (x + 0.05, y + 0.05, 0.025), RUBBER)
export("lsw_speaker", out)
