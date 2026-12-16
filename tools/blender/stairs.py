"""A maisonette's straight timber stair: oak treads with a rounded nosing, white painted risers, a closed stringer and
spandrel panel each side, and on the open side (+x) a newel post, square balusters and a sloping handrail.
Seven 20 cm rises over 2 m, rising toward the wall at y = 0 (the back); the boarding end faces -Y. Metres, bottom at
z = 0, centred on x = 0. Slots: Tread, Paint, Rail. Sets stretch it to the footprint (sets_a._stairs).
Run: blender -b --factory-startup --python tools/blender/stairs.py -- <OUT_DIR>"""
import bpy, bmesh, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, keep, made, export

OUT = sys.argv[sys.argv.index("--") + 1]
lin = lambda *c: tuple(v ** 2.2 for v in c)
W, D, H, N = 1.2, 2.0, 1.4, 7
RISE, RUN = H / N, D / N
SW = 0.04                 # stringer thickness
NOSE = 0.025              # how far a tread overhangs its riser


def prism(pts, x0, x1, m):
    """Extrude a (y, z) profile across x0..x1."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in pts]
    b = [bm.verts.new((x1, y, z)) for y, z in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m)


def build():
    tread, paint, rail = mat("Tread", lin(0.55, 0.40, 0.26), 0.45), mat("Paint", lin(0.86, 0.85, 0.82), 0.7), mat("Rail", lin(0.42, 0.29, 0.18), 0.4)
    x0, x1 = -W / 2 + SW, W / 2 - SW
    for k in range(N):                       # step k: its riser at the front of the tread, tread top at (k + 1) * RISE
        yf = -D + k * RUN                    # front face of this step's riser
        cube((x0, yf, k * RISE), (x1, yf + 0.018, (k + 1) * RISE - 0.03), paint)
        cube((x0, yf - NOSE, (k + 1) * RISE - 0.03), (x1, min(0.0, yf + RUN), (k + 1) * RISE), tread, bevel=0.008)
    # stringers: a band along the pitch, 25 cm deep, and a spandrel panel closing the triangle under the flight
    pitch = [(-D - NOSE, 0.0), (-D - NOSE, RISE + 0.06), (0.0, H + 0.06), (0.0, 0.0)]
    for xa, xb in ((-W / 2, -W / 2 + SW), (W / 2 - SW, W / 2)):
        prism(pitch, xa, xb, paint)
        cube((xa, -D - NOSE, 0), (xb, 0.0, 0.10), paint)                  # skirting along the floor
    # the open side: newel at the foot, newel at the top, sloping handrail, two square balusters per tread
    xr = W / 2 - 0.05
    cube((xr - 0.045, -D - NOSE + 0.01, 0), (xr + 0.045, -D - NOSE + 0.10, RISE + 0.95), rail, bevel=0.006)
    cube((xr - 0.05, -D - NOSE + 0.005, RISE + 0.95), (xr + 0.05, -D - NOSE + 0.105, RISE + 1.0), rail, bevel=0.012)
    cube((xr - 0.045, -0.09, 0), (xr + 0.045, 0.0, H + 0.95), rail, bevel=0.006)
    cube((xr - 0.05, -0.1, H + 0.95), (xr + 0.05, 0.0, H + 1.0), rail, bevel=0.012)
    ya, za, yb, zb = -D - NOSE + 0.10, RISE + 0.90, -0.09, H + 0.90            # handrail centreline, newel to newel
    prism([(ya, za - 0.035), (ya, za + 0.035), (yb, zb + 0.035), (yb, zb - 0.035)], xr - 0.03, xr + 0.03, rail)
    slope = (zb - za) / (yb - ya)
    for k in range(N):
        for f in (0.25, 0.75):
            y = -D + k * RUN + f * RUN
            if not ya + 0.05 < y < yb - 0.05:
                continue
            ztop = za + (y - ya) * slope - 0.03
            cube((xr - 0.016, y - 0.016, (k + 1) * RISE + 0.06), (xr + 0.016, y + 0.016, ztop), paint)
    # the wall side: a round rail on brackets
    xw = -W / 2 + SW + 0.07
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.022, depth=1.0)
    o = bpy.context.object
    import mathutils
    a, b = mathutils.Vector((xw, ya, za)), mathutils.Vector((xw, yb, zb))
    o.location = (a + b) / 2
    o.scale.z = (b - a).length
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = mathutils.Vector((0, 0, 1)).rotation_difference(b - a)
    keep(o, rail)
    for t in (0.15, 0.85):
        p = a + (b - a) * t
        cube((-W / 2 + SW, p.y - 0.012, p.z - 0.06), (xw, p.y + 0.012, p.z - 0.02), paint)


reset()
build()
bpy.ops.object.select_all(action="DESELECT")
for o in made:
    o.select_set(True)
bpy.context.view_layer.objects.active = made[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
os.makedirs(os.path.join(OUT, "lsw_stairs"), exist_ok=True)
export("lsw_stairs", os.path.join(OUT, "lsw_stairs", "lsw_stairs.gltf"))
o = bpy.context.view_layer.objects.active
co = [v.co for v in o.data.vertices]
lo, hi = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]
print("CHECK lsw_stairs", [round(v, 3) for v in lo], [round(v, 3) for v in hi], [m.name for m in o.data.materials])
