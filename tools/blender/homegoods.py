"""Everyday things in Singapore HDB flats and void decks: a rice cooker, a dish rack, a pedal bin, the red plastic stool,
a terrazzo drum stool, a stand fan, a wall cross, a shoe rack with shoes on it, a docked robot vacuum, a pail, an old city
bicycle, a laundry pole, a loafing ginger cat, a row of books, a row of boxes, an alarm clock, a toothbrush cup, a
suitcase, a pile of clothes, a sleeve caught in a wardrobe door, a child's shoes.
Metres, back on the wall at y = 0, front on -Y (UE +Y, "N"), bottom at z = 0, centred on x; each model is fitted to its
exact W x D x H box at the end (save). One glTF per model in OUT_DIR/lsw_<name>/.
Run: blender -b --factory-startup --python tools/blender/homegoods.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os
from math import radians, sin, cos, pi, sqrt, acos, exp, atan2
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, export, made

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
ONLY = {n.removeprefix("lsw_") for n in a[1].split(",")} if len(a) > 1 and a[1] else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
ORDER = []                                     # materials in the order made: recolourable slots first


def M(name, rgb, rough=0.5, metal=0.0, emit=0.0):
    m = mat(name, rgb, rough, metal, emit)
    ORDER.append(m)
    return m


# ---------------------------------------------------------------- parts
def link(data):
    o = bpy.data.objects.new("p", data)
    bpy.context.collection.objects.link(o)
    return o


def from_bm(bm, m, bevel=0.0, segs=3, more=()):
    """A mesh object from a bmesh; `more` materials follow m (slots must exist before to_mesh, or indices clamp)."""
    me = bpy.data.meshes.new("p")
    for x in (m, *more):
        me.materials.append(x)
    bm.to_mesh(me)
    bm.free()
    return keep(link(me), None, bevel, segs)


def box(lo, hi, m, bevel=0.0, segs=3):
    o = cube(lo, hi, m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, segs, "ANGLE"
    return o


def lathe(prof, m, at=(0, 0, 0), seg=40, closed=False, arc=None, bevel=0.0, segs=3):
    """Revolve [(r, z), ...] about the local z axis (then placed at `at`). Trace the outline bottom-up on the outside
    (closed: the whole loop) so normals face out. arc=(deg0, deg1) revolves part way and caps the ends."""
    bm = bmesh.new()
    angs = [radians(arc[0] + (arc[1] - arc[0]) * k / seg) for k in range(seg + 1)] if arc else [2 * pi * k / seg for k in range(seg)]
    n = len(angs)
    rings = [[bm.verts.new((r * cos(t), r * sin(t), z)) for t in angs] if r > 1e-6 else [bm.verts.new((0, 0, z))]
             for r, z in prof]
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for p, q in pairs:
        for k in range(n - 1 if arc else n):
            k1 = (k + 1) % n
            if len(p) == 1:
                bm.faces.new((p[0], q[k1], q[k]))
            elif len(q) == 1:
                bm.faces.new((p[k], p[k1], q[0]))
            else:
                bm.faces.new((p[k], p[k1], q[k1], q[k]))
    if arc and closed:
        bm.faces.new([r[0] for r in rings])
        bm.faces.new([r[-1] for r in rings])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, m, bevel, segs)
    o.location = at
    return o


def fillet(pts, rad, steps=4, cyclic=False):
    P = [Vector(p) for p in pts]
    if rad <= 0 or len(P) < 3:
        return P
    out, n = [], len(P)
    for i in range(n):
        if not cyclic and i in (0, n - 1):
            out.append(P[i])
            continue
        a_, p, b = P[i - 1], P[i], P[(i + 1) % n]
        t = min(rad, (p - a_).length / 2, (b - p).length / 2)
        s, e = p + (a_ - p).normalized() * t, p + (b - p).normalized() * t
        out += [(1 - f) ** 2 * s + 2 * (1 - f) * f * p + f * f * e for f in (k / steps for k in range(steps + 1))]
    return out


def tube(pts, r, m, res=1, cyclic=False, rad=0.0, steps=4, radii=None, caps=True):
    """A round wire/tube along a polyline (corners rounded by `rad`)."""
    pts = fillet(pts, rad, steps, cyclic)
    c = bpy.data.curves.new("t", "CURVE")
    c.dimensions, c.fill_mode = "3D", "FULL"
    c.bevel_depth, c.bevel_resolution, c.use_fill_caps = r, res, caps and not cyclic
    sp = c.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, (p, co) in enumerate(zip(sp.points, pts)):
        p.co = (*co, 1)
        if radii:
            p.radius = radii[i]
    sp.use_cyclic_u = cyclic
    return keep(link(c), m)


def btube(pts, r, m, res=2, resu=6, cyclic=False):
    """A tube along a smooth (auto-handle Bezier) curve through the points."""
    c = bpy.data.curves.new("t", "CURVE")
    c.dimensions, c.fill_mode, c.resolution_u = "3D", "FULL", resu
    c.bevel_depth, c.bevel_resolution, c.use_fill_caps = r, res, True
    sp = c.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, co in zip(sp.bezier_points, pts):
        p.co, p.handle_left_type, p.handle_right_type = co, "AUTO", "AUTO"
    sp.use_cyclic_u = cyclic
    return keep(link(c), m)


def rod(p0, p1, r, m, verts=16, r1=None, bevel=0.0):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    if r1 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r1, depth=d.length, location=(p0 + p1) / 2)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    return keep(o, m, bevel)


def torus(R, r, m, at, rot=(0, 0, 0), seg=48, mseg=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=mseg,
                                     location=at, rotation=rot)
    return active(m)


def ball(r, at, m, scale=(1, 1, 1), seg=24, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=at)
    o = active(m)
    o.scale = scale
    return o


def hexa(pts, m, bevel=0.0, segs=3):
    """A six-sided solid from 8 corners: the bottom four, then the top four above them, both in the same turn."""
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in pts]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return from_bm(bm, m, bevel, segs)


def bar(p0, p1, w, t, m, side=(1, 0, 0), bevel=0.0):
    """A flat bar from p0 to p1, w wide along `side`, t thick across it."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    n = d.cross(Vector(side)).normalized()
    s = n.cross(d)
    c = [s * (w / 2) * i + n * (t / 2) * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return hexa([p0 + o for o in c] + [p1 + o for o in c], m, bevel)


def loft(secs, m, caps=True, closed=True, bevel=0.0, segs=2, recalc=True):
    """Skin a list of sections (each a list of points, same count): quads between neighbours, ngon caps at the ends."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in s] for s in secs]
    n = len(rows[0])
    for p, q in zip(rows, rows[1:]):
        for j in range(n if closed else n - 1):
            j1 = (j + 1) % n
            bm.faces.new((p[j], p[j1], q[j1], q[j]))
    if caps and closed:
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return from_bm(bm, m, bevel, segs)


def solidify(o, t, offset=-1.0):
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = t, offset
    return o


def plane_uv(x0, x1, z0, z1, y, m):
    """A print/label plane facing -Y, UV 0..1 over it (u along +X, v up)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(radians(90), 0, 0))
    o = bpy.context.object
    o.scale = (x1 - x0, z1 - z0, 1)
    return keep(o, m)


def disc_uv(cx, cz, r, y, m, seg=48):
    """A round face facing -Y; UV 0..1 over its bounding square (u along +X, v up)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new((cx + r * cos(2 * pi * k / seg), y, cz + r * sin(2 * pi * k / seg))) for k in range(seg)]
    f = bm.faces.new(vs)
    for lp in f.loops:
        lp[uv].uv = ((lp.vert.co.x - cx) / (2 * r) + 0.5, (lp.vert.co.z - cz) / (2 * r) + 0.5)
    return from_bm(bm, m)


def toothed(n, r_tip, r_root, r_in, thick, m):
    """A flat toothed ring about local z (a chainring or a cog)."""
    bm, N = bmesh.new(), 2 * n
    ring = lambda radii, z: [bm.verts.new((radii[k] * cos(2 * pi * k / N), radii[k] * sin(2 * pi * k / N), z)) for k in range(N)]
    rad = [r_tip if k % 2 == 0 else r_root for k in range(N)]
    o0, o1, i0, i1 = ring(rad, -thick / 2), ring(rad, thick / 2), ring([r_in] * N, -thick / 2), ring([r_in] * N, thick / 2)
    for k in range(N):
        k1 = (k + 1) % N
        for f in ((o0[k], o0[k1], o1[k1], o1[k]), (i0[k1], i0[k], i1[k], i1[k1]), (o1[k], o1[k1], i1[k1], i1[k]),
                  (o0[k1], o0[k], i0[k], i0[k1])):
            bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return from_bm(bm, m)


def place(objs, loc=(0, 0, 0), quat=None, euler=None):
    """Move parts built about the origin as one: rotate (quaternion or euler) then translate."""
    for o in objs:
        if quat is not None:
            o.rotation_mode = "QUATERNION"             # switching mode converts the rotation it already has
            o.rotation_quaternion = quat @ o.rotation_quaternion
            o.location = Vector(loc) + quat @ Vector(o.location)
        else:
            if euler is not None:
                o.rotation_euler = euler
            o.location = Vector(loc) + Vector(o.location)


def interp(pts, u):
    """Through [(u, v), ...] with zero slope at each point (put points at the extremes)."""
    if u <= pts[0][0]:
        return pts[0][1]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u <= u1:
            f = (u - u0) / (u1 - u0)
            return v0 + (v1 - v0) * (1 - cos(pi * f)) / 2
    return pts[-1][1]


smooth = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (x - e0) / (e1 - e0))))
sgnpow = lambda v, e: (1 if v >= 0 else -1) * abs(v) ** e


# ---------------------------------------------------------------- export
def save(name, W, D, H):
    """Bake every part (modifiers, curves, metaballs) into one mesh in world space, fit it to the W x D x H box
    (x centred, back at y = 0, bottom at z = 0), and export."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm, mats = bmesh.new(), []
    for o in made:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        remap = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        for p in me.polygons:
            p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    s = (W / (hi.x - lo.x), D / (hi.y - lo.y), H / (hi.z - lo.z))
    cx = (lo.x + hi.x) / 2
    for v in bm.verts:
        v.co = Vector(((v.co.x - cx) * s[0], (v.co.y - hi.y) * s[1], (v.co.z - lo.z) * s[2]))
    print("FIT", name, "scale %.3f %.3f %.3f" % s, "built %.3f x %.3f x %.3f" % tuple(hi - lo))
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    order = sorted(range(len(mats)), key=lambda i: ORDER.index(mats[i]) if mats[i] in ORDER else 99)
    rank = {old: new for new, old in enumerate(order)}
    for f in bm.faces:
        f.material_index = rank[f.material_index]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for i in order:
        me.materials.append(mats[i])
    for o in list(made):
        bpy.data.objects.remove(o)
    made.clear()
    made.append(link(me))
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    print("TRIS", name, tris, "SLOTS", [m.name for m in me.materials])


MODELS = {}


def model(name, W, D, H):
    def reg(fn):
        MODELS[name] = (fn, W, D, H)
        return fn
    return reg


# ---------------------------------------------------------------- the kitchen
@model("rice_cooker", 0.30, 0.28, 0.26)
def rice_cooker():
    """A classic white rice cooker: oval body on a dark foot, domed steel lid with a black knob and steam vent, the
    carry handle folded back round the body, a dark front panel with its two lamps and the orange cook lever."""
    BODY, LID = M("Body", lin(0.94, 0.93, 0.9), 0.35), M("Lid", lin(0.78, 0.79, 0.8), 0.3, 0.3)
    BTN, TRIM = M("Button", lin(0.9, 0.42, 0.1), 0.4), M("Trim", lin(0.14, 0.14, 0.15), 0.5)
    LAMP = M("Lamp", lin(1.0, 0.45, 0.15), 0.3, emit=3.0)
    C, SX, SY = (0, -0.138, 0), 1.06, 0.95            # oval in plan: 0.30 wide over 0.28 deep

    def oval(o):
        o.scale = (SX, SY, 1)
        return o
    oval(lathe([(0, 0), (0.112, 0), (0.119, 0.004), (0.122, 0.014), (0, 0.014)], TRIM, C, 48))
    oval(lathe([(0, 0.01), (0.12, 0.01), (0.128, 0.018), (0.133, 0.032), (0.135, 0.06), (0.136, 0.12), (0.134, 0.158),
                (0.129, 0.172), (0.121, 0.18), (0.116, 0.183), (0, 0.183)], BODY, C, 48))
    oval(lathe([(0, 0.181), (0.122, 0.181), (0.127, 0.185), (0.128, 0.19), (0.125, 0.196), (0.115, 0.206),
                (0.095, 0.219), (0.065, 0.23), (0.03, 0.236), (0, 0.237)], LID, C, 48))
    lathe([(0, 0.234), (0.02, 0.234), (0.023, 0.24), (0.021, 0.25), (0.015, 0.258), (0, 0.26)], TRIM, C, 24)   # knob
    lathe([(0, 0.224), (0.01, 0.224), (0.01, 0.233), (0.007, 0.236), (0, 0.236)], TRIM, (0, C[1] + 0.06, 0), 16)  # vent
    rx, ry = 0.136 * SX, 0.136 * SY
    for s in (-1, 1):                                  # the handle's pivot bosses
        rod((s * (rx - 0.004), C[1], 0.165), (s * (rx + 0.006), C[1], 0.165), 0.016, BODY, 24)
    tube([((rx + 0.004) * cos(t), C[1] + (ry + 0.004) * sin(t), 0.165 - 0.045 * sin(t))
          for t in (pi * k / 32 for k in range(33))], 0.0055, BODY, res=2)   # handle, folded back
    yf = C[1] - ry
    box((-0.05, yf - 0.006, 0.088), (0.05, yf + 0.012, 0.128), TRIM, 0.005)       # the panel: a strip for the
    box((-0.038, yf - 0.0075, 0.098), (0.016, yf, 0.118), BODY, 0.002)             # printed words, two lamps
    for z in (0.101, 0.115):
        rod((0.031, yf - 0.005, z), (0.031, yf - 0.0075, z), 0.0042, LAMP, 16)
    box((-0.027, yf - 0.004, 0.044), (0.027, yf + 0.01, 0.07), TRIM, 0.003)
    box((-0.02, yf - 0.013, 0.05), (0.02, yf + 0.004, 0.064), BTN, 0.004)   # the cook lever


PLATE_PROF = [(0, 0.003), (0.05, 0.003), (0.052, 0), (0.058, 0), (0.06, 0.004), (0.085, 0.014), (0.094, 0.019),
              (0.095, 0.021), (0.093, 0.022), (0.084, 0.018), (0.062, 0.008), (0, 0.007)]
BOWL_PROF = [(0, 0.003), (0.024, 0.003), (0.025, 0), (0.03, 0), (0.031, 0.008), (0.045, 0.02), (0.057, 0.04),
             (0.0625, 0.058), (0.061, 0.06), (0.058, 0.0575), (0.052, 0.04), (0.04, 0.022), (0.02, 0.012), (0, 0.011)]
MUG_PROF = [(0, 0), (0.033, 0), (0.036, 0.003), (0.0395, 0.012), (0.04, 0.066), (0.0385, 0.07), (0.035, 0.07),
            (0.0345, 0.066), (0.034, 0.012), (0, 0.01)]


@model("dish_rack", 0.45, 0.30, 0.32)
def dish_rack():
    """A two-tier stainless wire dish rack on rubber feet: plates standing in the prongs of the lower basket, two bowls
    and a mug upside down on the shelf above."""
    STEEL, PLATE = M("Steel", lin(0.77, 0.78, 0.79), 0.3, 0.3), M("Plate", lin(0.94, 0.94, 0.91), 0.25)
    CUP, RUB = M("Cup", lin(0.52, 0.7, 0.8), 0.25), M("Rubber", lin(0.1, 0.1, 0.1), 0.7)
    X0, X1, Y0, Y1, r = -0.218, 0.218, -0.292, -0.008, 0.0021
    x0, x1, y0, y1 = X0 + 0.005, X1 - 0.005, Y0 + 0.005, Y1 - 0.005
    loop = lambda z: tube([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 0.0028, STEEL, cyclic=True, rad=0.02)
    lerp = lambda p, q, n: [p + (q - p) * i / (n - 1) for i in range(n)]
    for x in (X0, X1):                                  # side frames: one bent wire each, on rubber feet
        tube([(x, Y0, 0.014), (x, Y0, 0.29), (x, Y1, 0.29), (x, Y1, 0.014)], 0.003, STEEL, cyclic=True, rad=0.025)
        for y in (Y0, Y1):
            lathe([(0, 0), (0.006, 0), (0.0065, 0.012), (0.004, 0.017), (0, 0.017)], RUB, (x, y, 0), 16)
    loop(0.035)                                         # the lower basket: floor, rim, side wires, plate prongs
    loop(0.11)
    for x in lerp(x0 + 0.012, x1 - 0.012, 15):
        tube([(x, y0, 0.035), (x, y1, 0.035)], r, STEEL)
    for y in (-0.2, -0.1):
        tube([(x0, y, 0.031), (x1, y, 0.031)], r, STEEL)
    for x in lerp(x0 + 0.03, x1 - 0.03, 11):
        for y in (y0, y1):
            tube([(x, y, 0.035), (x, y, 0.11)], r, STEEL)
    for y in lerp(y0 + 0.04, y1 - 0.04, 5):
        for x in (x0, x1):
            tube([(x, y, 0.035), (x, y, 0.11)], r, STEEL)
    for k in range(9):
        x = -0.2 + 0.03 * k
        for y in (-0.235, -0.065):
            tube([(x - 0.004, y, 0.035), (x - 0.004, y, 0.125), (x + 0.004, y, 0.125), (x + 0.004, y, 0.035)], r, STEEL, rad=0.004)
    for k in range(4):                                  # plates on edge, leaning a little
        o = lathe(PLATE_PROF, PLATE, (0, 0, 0), 48)
        o.rotation_euler = (0, radians(96), 0)
        o.location = (-0.196 + 0.03 * k, -0.15, 0.0372 + 0.095)
    loop(0.245)                                         # the upper shelf and its guard rail
    for y in lerp(y0 + 0.012, y1 - 0.012, 11):
        tube([(x0, y, 0.245), (x1, y, 0.245)], r, STEEL)
    for y in (y0, y1):
        tube([(x0, y, 0.27), (x1, y, 0.27)], r, STEEL)
        for x in lerp(x0 + 0.04, x1 - 0.04, 5):
            tube([(x, y, 0.245), (x, y, 0.27)], r, STEEL)
    for x, y in ((-0.135, -0.15), (-0.005, -0.152)):    # bowls upside down
        o = lathe(BOWL_PROF, PLATE, (x, y, 0.2471 + 0.06), 40)
        o.rotation_euler = (pi, 0, 0)
    mug = [lathe(MUG_PROF, CUP, (0, 0, 0), 32),
           tube([(0.039, 0, 0.056), (0.06, 0, 0.054), (0.064, 0, 0.035), (0.058, 0, 0.018), (0.039, 0, 0.016)], 0.005, CUP, res=2, rad=0.01)]
    place(mug, (0.135, -0.14, 0.2471 + 0.07), euler=(pi, 0, radians(-60)))


@model("pedal_bin", 0.28, 0.30, 0.42)
def pedal_bin():
    """A round brushed-steel pedal bin: black base ring and pedal, rolled top bead, low domed lid on a rear hinge."""
    STEEL, RUB = M("Steel", lin(0.74, 0.75, 0.76), 0.35, 0.3), M("Rubber", lin(0.07, 0.07, 0.075), 0.6)
    C = (0, -0.145, 0)
    lathe([(0, 0), (0.134, 0), (0.139, 0.004), (0.14, 0.012), (0.14, 0.03), (0.137, 0.034), (0, 0.034)], RUB, C, 64)
    lathe([(0, 0.03), (0.135, 0.03), (0.136, 0.036), (0.136, 0.368), (0.138, 0.371), (0.1385, 0.377), (0.136, 0.38),
           (0, 0.38)], STEEL, C, 64)
    lathe([(0, 0.381), (0.137, 0.381), (0.1395, 0.384), (0.1395, 0.39), (0.136, 0.395), (0.125, 0.402), (0.095, 0.411),
           (0.05, 0.4175), (0, 0.419)], STEEL, C, 64)
    torus(0.136, 0.0015, STEEL, (C[0], C[1], 0.065), seg=64, mseg=6)
    box((-0.04, -0.016, 0.352), (0.04, 0.0, 0.392), RUB, 0.004)          # the lid hinge at the back
    ped = [box((-0.055, -0.035, -0.006), (0.055, 0.0, 0.01), RUB, 0.004)]
    ped += [box((-0.048, -0.031 + 0.009 * k, 0.009), (0.048, -0.027 + 0.009 * k, 0.0125), RUB, 0.0012) for k in range(3)]
    place(ped, (0, -0.265, 0.02), euler=(radians(-5), 0, 0))


@model("plastic_stool", 0.32, 0.32, 0.45)
def plastic_stool():
    """The red moulded plastic stool: round top with a finger hole, a skirt ribbed underneath, four splayed channel
    legs held by a ring."""
    RED = M("Plastic", lin(0.78, 0.09, 0.08), 0.45)
    C = (0, -0.16, 0)
    lathe([(0.016, 0.437), (0.131, 0.437), (0.131, 0.408), (0.133, 0.404), (0.137, 0.404), (0.139, 0.408), (0.14, 0.44),
           (0.1405, 0.446), (0.137, 0.45), (0.03, 0.45), (0.021, 0.4485), (0.0165, 0.4445)], RED, C, 64, closed=True)
    for k in range(36):                                 # the ribs under the top, inside the skirt
        o = box((0.095, -0.0014, 0.416), (0.1315, 0.0014, 0.4375), RED)
        o.location, o.rotation_euler = C, (0, 0, radians(10 * k + 5))
    for k in range(4):                                  # legs: an outer wall and two flanges, wider at the top
        th = radians(90 * k)
        legs = [hexa([(0.154, -0.022, 0), (0.16, -0.022, 0), (0.16, 0.022, 0), (0.154, 0.022, 0),
                      (0.115, -0.032, 0.437), (0.121, -0.032, 0.437), (0.121, 0.032, 0.437), (0.115, 0.032, 0.437)], RED, 0.002)]
        for s in (-1, 1):
            y0, y1, Y0, Y1 = sorted((s * 0.0165, s * 0.022)) + sorted((s * 0.0265, s * 0.032))
            legs.append(hexa([(0.138, y0, 0), (0.155, y0, 0), (0.155, y1, 0), (0.138, y1, 0),
                              (0.094, Y0, 0.437), (0.116, Y0, 0.437), (0.116, Y1, 0.437), (0.094, Y1, 0.437)], RED, 0.002))
        place(legs, C, euler=(0, 0, th))
    lathe([(0.142, 0.092), (0.148, 0.092), (0.148, 0.113), (0.142, 0.113)], RED, C, 64, closed=True, bevel=0.002)   # ring


@model("drum_stool", 0.38, 0.38, 0.45)
def drum_stool():
    """A void-deck terrazzo drum stool, waisted, its seat slab marked off by a groove."""
    STONE = M("Stone", lin(0.62, 0.61, 0.58), 0.55)
    lathe([(0, 0), (0.178, 0), (0.186, 0.004), (0.19, 0.012), (0.19, 0.03), (0.18, 0.06), (0.155, 0.12), (0.138, 0.18),
           (0.133, 0.225), (0.138, 0.27), (0.155, 0.33), (0.178, 0.39), (0.184, 0.403), (0.181, 0.407), (0.19, 0.412),
           (0.19, 0.437), (0.186, 0.446), (0.178, 0.45), (0, 0.45)], STONE, (0, -0.19, 0), 64)


@model("pail", 0.32, 0.32, 0.30)
def pail():
    """A plastic pail with a rolled rim, two ribs, ears, and a wire bail folded down over the front with its grip."""
    BLUE, METAL = M("Plastic", lin(0.16, 0.42, 0.78), 0.4), M("Metal", lin(0.72, 0.72, 0.73), 0.35, 0.3)
    C = (0, -0.16, 0)
    lathe([(0, 0.004), (0.11, 0.004), (0.112, 0.0), (0.118, 0.0), (0.121, 0.008), (0.15, 0.262), (0.152, 0.272),
           (0.158, 0.274), (0.161, 0.279), (0.161, 0.294), (0.158, 0.3), (0.151, 0.3), (0.147, 0.296), (0.146, 0.27),
           (0.116, 0.014), (0, 0.012)], BLUE, C, 48)
    for z in (0.215, 0.235):
        r = 0.121 + 0.029 * (z - 0.008) / 0.254
        torus(r, 0.002, BLUE, (C[0], C[1], z), seg=48, mseg=6)
    for s in (-1, 1):                                   # ears under the rim
        x0, x1 = sorted((s * 0.146, s * 0.163))
        box((x0, C[1] - 0.013, 0.258), (x1, C[1] + 0.013, 0.286), BLUE, 0.003)
    R, al, zh = 0.158, radians(105), 0.278
    pt = lambda t: (R * cos(t), C[1] - R * sin(t) * sin(al), zh + R * sin(t) * cos(al))
    tube([(0.15, C[1], zh)] + [pt(pi * k / 40) for k in range(41)] + [(-0.15, C[1], zh)], 0.0025, METAL)
    tube([pt(pi * (0.4 + 0.2 * k / 10)) for k in range(11)], 0.008, BLUE, res=2)   # the grip


# ---------------------------------------------------------------- the living room
@model("stand_fan", 0.45, 0.40, 1.15)
def stand_fan():
    """A pedestal fan: weighted round base with piano keys, telescopic pole and height collar, tilt joint, motor
    housing, rear and front wire guards (rings and spokes) on a rim, three pitched blades on a hub, a front badge."""
    PL, GD, BL = M("Plastic", lin(0.93, 0.93, 0.91), 0.4), M("Guard", lin(0.82, 0.83, 0.85), 0.25, 0.35), \
        M("Blade", lin(0.66, 0.8, 0.9), 0.3)
    YP, ZC, RG, FY = -0.2, 0.925, 0.218, -0.31
    along_y = (pi / 2, 0, 0)                             # a lathe made about z, turned to point to the front (-Y)
    lathe([(0, 0), (0.19, 0), (0.197, 0.004), (0.2, 0.014), (0.197, 0.026), (0.185, 0.036), (0.14, 0.048),
           (0.08, 0.056), (0.035, 0.06), (0, 0.06)], PL, (0, YP, 0), 64)
    lathe([(0, 0.055), (0.03, 0.055), (0.03, 0.075), (0.022, 0.09), (0, 0.09)], PL, (0, YP, 0), 32)
    box((-0.065, -0.375, 0.01), (0.065, -0.312, 0.06), PL, 0.008)                 # key housing on the base
    for i, x in enumerate((-0.045, -0.015, 0.015, 0.045)):
        box((x - 0.012, -0.37, 0.054 if i == 1 else 0.058), (x + 0.012, -0.328, 0.064 if i == 1 else 0.068), BL, 0.003)
    rod((0, YP, 0.08), (0, YP, 0.62), 0.016, PL, 24)
    lathe([(0, 0.595), (0.022, 0.595), (0.024, 0.605), (0.024, 0.625), (0.018, 0.635), (0, 0.635)], PL, (0, YP, 0), 24)
    rod((0, YP - 0.02, 0.615), (0, YP - 0.04, 0.615), 0.006, PL, 12)
    rod((0, YP - 0.036, 0.615), (0, YP - 0.044, 0.615), 0.012, PL, 16, bevel=0.002)
    rod((0, YP, 0.63), (0, YP, 0.83), 0.011, GD, 20)
    box((-0.022, YP - 0.025, 0.82), (0.022, YP + 0.025, 0.86), PL, 0.008)       # tilt joint
    rod((0.022, YP, 0.845), (0.036, YP, 0.845), 0.012, PL, 16, bevel=0.002)
    box((-0.016, YP - 0.01, 0.85), (0.016, YP + 0.07, 0.875), PL, 0.006)
    o = lathe([(0, 0), (0.03, 0), (0.05, 0.006), (0.064, 0.02), (0.072, 0.045), (0.075, 0.09), (0.073, 0.14),
               (0.066, 0.165), (0.05, 0.18), (0.035, 0.19), (0, 0.192)], PL, (0, -0.07, ZC), 48)
    o.rotation_euler = along_y                          # motor housing, nose at y = -0.262
    for rr in (0.025, 0.045):                           # vents on its back
        torus(rr, 0.002, GD, (0, -0.071, ZC), along_y, 40, 6)
    rod((0, -0.26, ZC), (0, -0.29, ZC), 0.006, GD, 12)
    o = lathe([(0, 0), (0.04, 0), (0.045, 0.005), (0.045, 0.022), (0.04, 0.028), (0, 0.03)], BL, (0, -0.282, ZC), 32)
    o.rotation_euler = along_y                          # hub
    o = lathe([(0, 0), (0.03, 0), (0.028, 0.01), (0.018, 0.02), (0, 0.024)], PL, (0, -0.311, ZC), 32)
    o.rotation_euler = along_y                          # spinner
    for k in range(3):                                  # blades
        al = radians(90 + 120 * k)
        bm, grid, NT, NU = bmesh.new(), [], 14, 6
        for i in range(NT + 1):
            f = 1 - (1 - i / NT) ** 1.5
            t = 0.042 + 0.158 * f
            c = 0.035 + 0.08 * sin(min(1, (t - 0.042) / 0.108) * pi / 2) if t < 0.15 else \
                0.115 * sqrt(max(0.0, 1 - ((t - 0.15) / 0.05) ** 2))
            c, sw, p = max(c, 0.008), 0.025 * f * f, radians(24 - 10 * f)
            row = []
            for j in range(NU + 1):
                u = j / NU - 0.5
                et, ea = (u * c + sw) * cos(p), u * c * sin(p) + 0.004 * (1 - 4 * u * u)
                row.append(bm.verts.new((t * cos(al) - et * sin(al), -0.297 - ea, ZC + t * sin(al) + et * cos(al))))
            grid.append(row)
        for i in range(NT):
            for j in range(NU):
                bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
        solidify(from_bm(bm, BL), 0.0025, 0)
    yf = lambda s: FY - 0.07 * sqrt(max(0.0, 1 - (s / RG) ** 2))     # front guard dome
    yb = lambda s: FY + 0.065 * sqrt(max(0.0, 1 - (s / RG) ** 2))    # rear guard dome
    lathe([(0.212, -0.008), (0.221, -0.008), (0.221, 0.008), (0.212, 0.008)], GD, (0, FY, ZC), 72,
          closed=True, bevel=0.002).rotation_euler = along_y                   # the rim band
    for k in range(6):                                  # rim clips: thin radially, long round the rim
        t = radians(60 * k + 30)
        o = box((-0.004, FY - 0.011, -0.008), (0.004, FY + 0.011, 0.008), PL, 0.002)
        o.location, o.rotation_euler = (0.221 * cos(t), 0, ZC + 0.221 * sin(t)), (0, -t, 0)
    for s in (0.06, 0.1, 0.14, 0.18):
        torus(s, 0.0013, GD, (0, yf(s), ZC), along_y, 64, 6)
    for s in (0.062, 0.11, 0.16, 0.2):
        torus(s, 0.0013, GD, (0, yb(s), ZC), along_y, 64, 6)
    for k in range(36):
        ph = 2 * pi * k / 36 + 0.05
        tube([(s * cos(ph), yf(s), ZC + s * sin(ph)) for s in (0.038 + (RG - 0.038) * i / 7 for i in range(8))], 0.0012, GD, res=0)
    for k in range(30):
        ph = 2 * pi * k / 30
        tube([(s * cos(ph), yb(s), ZC + s * sin(ph)) for s in (0.06 + (RG - 0.06) * i / 6 for i in range(7))], 0.0012, GD, res=0)
    o = lathe([(0, 0), (0.04, 0), (0.04, 0.004), (0.034, 0.009), (0, 0.011)], PL, (0, yf(0.0) + 0.006, ZC), 40)
    o.rotation_euler = along_y                          # badge


@model("cross", 0.24, 0.03, 0.36)
def cross():
    """A plain wooden wall cross, its edges chamfered."""
    WOOD = M("Wood", lin(0.26, 0.15, 0.09), 0.5)
    a_, H, W, zb, zt = 0.0225, 0.36, 0.24, 0.2325, 0.2775
    out = [(-a_, 0), (a_, 0), (a_, zb), (W / 2, zb), (W / 2, zt), (a_, zt), (a_, H), (-a_, H), (-a_, zt), (-W / 2, zt),
           (-W / 2, zb), (-a_, zb)]
    loft([[(x, -0.03, z) for x, z in out], [(x, 0, z) for x, z in out]], WOOD, bevel=0.005, segs=1)


@model("laundry_pole", 2.40, 0.30, 0.12)
def laundry_pole():
    """An aluminium laundry pole resting in two wall brackets, plastic end caps, three clothes pegs hanging on it."""
    POLE, PEG = M("Pole", lin(0.8, 0.81, 0.82), 0.35, 0.3), M("Peg", lin(0.93, 0.42, 0.58), 0.4)
    CAP, METAL = M("Cap", lin(0.2, 0.2, 0.22), 0.5), M("Metal", lin(0.6, 0.6, 0.62), 0.45, 0.3)
    R, Y, Z = 0.019, -0.27, 0.101
    rod((-1.184, Y, Z), (1.184, Y, Z), R, POLE, 32)
    for s in (-1, 1):
        o = lathe([(0, 0), (0.0205, 0), (0.0205, 0.011), (0.018, 0.015), (0, 0.016)], CAP, (s * 1.184, Y, Z), 32)
        o.rotation_euler = (0, s * pi / 2, 0)
    for x in (-0.9, 0.9):                               # wall brackets: a plate and a J-hook rod under the pole
        box((x - 0.025, -0.006, 0.045), (x + 0.025, 0, 0.11), METAL, 0.002)
        tube([(x, -0.003, 0.0775), (x, Y - 0.022, 0.0775), (x, Y - 0.025, 0.11)], 0.0055, METAL, res=2, rad=0.018)
    for x in (-0.35, 0.12, 0.55):                       # pegs, their jaws open on the pole, handles squeezed
        for s in (-1, 1):
            bar((x, Y + s * 0.0115, 0.088), (x, Y + s * 0.0035, 0.0), 0.01, 0.0045, PEG, bevel=0.0012)
        tube([(x - 0.0065 + 0.013 * k / 36, Y + 0.0062 * cos(2 * pi * k / 12), 0.05 + 0.0062 * sin(2 * pi * k / 12))
              for k in range(37)], 0.0009, METAL, res=0)   # the spring coil across the waist


# ---------------------------------------------------------------- shoes
SHOES = {
    # L: length; heel/arch/ball/toe half widths; heel & toe rounds (u); sole thickness heel, fore; toe spring;
    # upper height profile; foot opening centre, half length (u), half width (fraction of the local width)
    "sneaker": dict(L=0.275, hw=0.031, aw=0.029, bw=0.045, tw=0.042, uh=0.11, ut=0.85, sh=0.03, sf=0.022, spring=0.013,
                    hp=[(0, 0.056), (0.12, 0.064), (0.32, 0.066), (0.5, 0.062), (0.62, 0.054), (0.78, 0.04),
                        (0.92, 0.03), (1.0, 0.016)], uo=0.26, au=0.23, ax=0.68, collar=0.0055, laces=5, tongue=True),
    "canvas": dict(L=0.255, hw=0.029, aw=0.027, bw=0.042, tw=0.04, uh=0.11, ut=0.84, sh=0.019, sf=0.016, spring=0.009,
                   hp=[(0, 0.045), (0.25, 0.05), (0.48, 0.05), (0.62, 0.043), (0.8, 0.031), (0.93, 0.024), (1.0, 0.012)],
                   uo=0.28, au=0.25, ax=0.7, collar=0.003, laces=5, toecap=True, stripe=True),
    "kid": dict(L=0.14, hw=0.023, aw=0.022, bw=0.031, tw=0.03, uh=0.16, ut=0.76, sh=0.016, sf=0.013, spring=0.008,
                hp=[(0, 0.05), (0.25, 0.055), (0.5, 0.052), (0.65, 0.043), (0.82, 0.031), (1.0, 0.015)],
                uo=0.26, au=0.22, ax=0.66, collar=0.004, straps=(0.52, 0.66), toecap=True, worn=True),
}


def shoe(kind, at, yaw, left, S, SOLE, INS, STRAP=None):
    """One shoe, toe to -Y, built about its own origin (ground, mid-length) then turned by yaw and moved to `at`."""
    i0, sx = len(made), -1 if left else 1
    q = dict(SHOES.get(kind, SHOES["sneaker"]))
    if kind == "slipper":
        q.update(L=0.26, hw=0.033, aw=0.031, bw=0.046, tw=0.043, uh=0.12, ut=0.84)
    L = q["L"]

    def W(u):
        if u < q["uh"]:
            return q["hw"] * sqrt(max(0.0, 1 - ((q["uh"] - u) / q["uh"]) ** 2))
        if u > q["ut"]:
            return q["tw"] * sqrt(max(0.0, 1 - ((u - q["ut"]) / (1 - q["ut"])) ** 2))
        return interp([(q["uh"], q["hw"]), (0.4, q["aw"]), (0.72, q["bw"]), (q["ut"], q["tw"])], u)
    cen = lambda u: 0.004 * sin(pi * u) * L / 0.275
    Y = lambda u: (0.5 - u) * L
    zb = lambda u: q.get("spring", 0) * max(0.0, (u - 0.68) / 0.32) ** 2 + 0.004 * max(0.0, 1 - u / 0.05) ** 2
    th = lambda u: interp([(0.15, q.get("sh", 0.015)), (0.7, q.get("sf", 0.015))], u)
    zt = lambda u: zb(u) + th(u)
    us = [0.5 - 0.5 * cos(pi * i / 33) for i in range(34)]
    X = lambda x: sx * x

    def sole_loft(z0f, z1f, m, grow=0.0, bevel=0.004):
        secs = []
        for u in us:
            w = max(W(u), 0.002) + grow
            secs.append([(X(cen(u) + w), Y(u), z0f(u)), (X(cen(u) + w), Y(u), z1f(u)), (X(cen(u) - w), Y(u), z1f(u)),
                         (X(cen(u) - w), Y(u), z0f(u))])
        return loft(secs, m, bevel=bevel, segs=2)

    if kind == "slipper":
        sole_loft(zb, lambda u: zb(u) + 0.008, S, bevel=0.003)
        sole_loft(lambda u: zb(u) + 0.008, lambda u: zb(u) + 0.015, SOLE, bevel=0.003)
        t = lambda u: zb(u) + 0.015
        post = (X(cen(0.79) - 0.32 * W(0.79)), Y(0.79), t(0.79))
        top = (post[0], post[1], post[2] + 0.017)
        rod(post, top, 0.0045, S, 12)
        for side, ue in ((1, 0.47), (-1, 0.5)):
            mid = (X(cen(0.63) + side * 0.62 * W(0.63)), Y(0.63), t(0.63) + 0.027)
            end = (X(cen(ue) + side * 0.97 * W(ue)), Y(ue), t(ue) + 0.002)
            btube([top, mid, end], 0.0045, S, res=1)
    else:
        sole_loft(zb, lambda u: zt(u) + (0.008 if u > 0.9 and kind == "sneaker" else 0), SOLE)
        if q.get("stripe"):
            sole_loft(lambda u: zb(u) + 0.007, lambda u: zb(u) + 0.0095, INS, grow=0.0008, bevel=0)
        hp = lambda u: interp(q["hp"], u)
        e = lambda u, c: ((u - q["uo"]) / q["au"]) ** 2 + (c * 0.97 / q["ax"]) ** 2

        def dome(u, ph, lift=0.0):
            w, c = W(u) * 0.97 + lift, cos(ph)
            z = zt(u) - 0.003 + hp(u) * max(sin(ph), 0) ** 0.55
            if q.get("worn"):                           # creases across the flex of the vamp
                z -= 0.0018 * sin(ph) * (exp(-((u - 0.63) / 0.018) ** 2) + exp(-((u - 0.7) / 0.015) ** 2))
            ee = e(u, c)
            if ee < 1:                                  # the foot opening: down to the insole
                z = zt(u) + 0.002 + (z - zt(u) - 0.002) * smooth(0.8, 1.0, ee)
            return Vector((X(cen(u) + w * c), Y(u), z + lift))
        NP = 20
        bm = bmesh.new()
        grid = [[bm.verts.new(dome(u, pi * j / NP)) for j in range(NP + 1)] for u in us]
        for i in range(len(us) - 1):
            for j in range(NP):
                f = bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
                um, cm = (us[i] + us[i + 1]) / 2, cos(pi * (j + 0.5) / NP)
                f.material_index = 1 if e(um, cm) < 0.9 else 2 if q.get("toecap") and um > 0.84 else 0
        if sx < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        from_bm(bm, S, more=(INS, SOLE))               # upper, insole in the opening, rubber toe cap
        ring = []                                       # the padded collar round the opening
        for k in range(48):
            t = 2 * pi * k / 48
            u = q["uo"] + q["au"] * cos(t)
            c = q["ax"] / 0.97 * sin(t) * 0.999
            p = dome(u, acos(max(-1, min(1, c))))
            ring.append((p.x, p.y, max(p.z, zt(u) + 0.004) + q["collar"] * 0.3))
        tube(ring, q["collar"], S, res=2, cyclic=True)
        uf = q["uo"] + q["au"]
        for k in range(q.get("laces", 0)):
            u = uf + 0.015 + k * 0.032 * 0.275 / L
            tube([dome(u, acos(c)) + Vector((0, 0, 0.002)) for c in (-0.42, -0.2, 0, 0.2, 0.42)], 0.0022, SOLE, res=1)
        if q.get("tongue"):
            p0 = dome(uf - 0.01, pi / 2)
            bar((p0.x, p0.y, zt(uf) + 0.01), (p0.x, Y(uf - 0.1), zt(uf - 0.1) + hp(uf) + 0.006),
                2 * 0.55 * q["ax"] * W(uf - 0.05), 0.005, S, bevel=0.0018)
        for us_ in q.get("straps", ()):                 # velcro straps over the instep, a tab on the outer side
            bm = bmesh.new()
            ss = [us_ - 0.05 + 0.1 * i / 3 for i in range(4)]
            phs = [pi * (0.06 + 0.88 * j / 14) for j in range(15)]
            g = [[bm.verts.new(dome(u, ph, 0.0016)) for ph in phs] for u in ss]
            for i in range(3):
                for j in range(14):
                    bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]))
            if sx < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
            solidify(from_bm(bm, STRAP), 0.002, 1)
            p = dome(us_, pi * 0.06, 0.003)
            bar((p.x, p.y, p.z + 0.004), (p.x + X(0.004), p.y, p.z - 0.008), 0.1 * L, 0.0025, STRAP, side=(0, 1, 0), bevel=0.001)
    quat = Quaternion((0, 0, 1), yaw)
    place(made[i0:], at, quat=quat)


@model("shoe_rack", 0.80, 0.32, 0.50)
def shoe_rack():
    """A two-tier slatted black metal shoe rack: sneakers below, white canvas school shoes and slippers on top."""
    FR, S1 = M("Frame", lin(0.09, 0.09, 0.095), 0.45, 0.2), M("Shoe1", lin(0.2, 0.26, 0.38), 0.6)
    S2, S3 = M("Shoe2", lin(0.92, 0.92, 0.9), 0.75), M("Shoe3", lin(0.18, 0.36, 0.7), 0.5)
    SOLE, INS = M("Sole", lin(0.93, 0.92, 0.88), 0.6), M("Insole", lin(0.12, 0.12, 0.13), 0.8)
    RUB = M("Rubber", lin(0.05, 0.05, 0.05), 0.7)
    for x in (-0.39, 0.39):
        for y in (-0.31, -0.01):
            box((x - 0.01, y - 0.01, 0.01), (x + 0.01, y + 0.01, 0.42), FR, 0.003)
            box((x - 0.011, y - 0.011, 0), (x + 0.011, y + 0.011, 0.012), RUB, 0.003)
            box((x - 0.011, y - 0.011, 0.418), (x + 0.011, y + 0.011, 0.426), RUB, 0.003)
    for zt in (0.135, 0.42):
        for x in (-0.39, 0.39):
            box((x - 0.009, -0.3, zt - 0.022), (x + 0.009, -0.02, zt - 0.004), FR, 0.002)
        box((-0.008, -0.3, zt - 0.018), (0.008, -0.02, zt - 0.004), FR, 0.002)
        for y in (-0.31, -0.01):
            box((-0.38, y - 0.008, zt - 0.022), (0.38, y + 0.008, zt - 0.006), FR, 0.002)
        for k in range(6):
            y0 = -0.3 + k * 0.0466
            box((-0.385, y0, zt - 0.004), (0.385, y0 + 0.03, zt), FR, 0.0015)
    for left, dx, yaw in ((False, 0.056, -0.06), (True, -0.056, 0.05)):
        shoe("sneaker", (-0.18 + dx, -0.165, 0.135), yaw, left, S1, SOLE, INS)
        shoe("canvas", (-0.2 + dx, -0.16, 0.42), yaw, left, S2, SOLE, INS)
        shoe("slipper", (0.19 + dx * 1.05, -0.17, 0.42), yaw * 1.5, left, S3, SOLE, INS)


@model("kid_shoes", 0.16, 0.14, 0.07)
def kid_shoes():
    """A pair of small child's velcro sneakers, side by side, a bit worn."""
    UP, SOLE = M("Upper", lin(0.72, 0.14, 0.12), 0.65), M("Sole", lin(0.86, 0.84, 0.78), 0.7)
    STRAP, INS = M("Strap", lin(0.14, 0.17, 0.3), 0.7), M("Insole", lin(0.16, 0.15, 0.15), 0.8)
    shoe("kid", (0.04, -0.07, 0), -0.08, False, UP, SOLE, INS, STRAP)
    shoe("kid", (-0.04, -0.07, 0), 0.06, True, UP, SOLE, INS, STRAP)


@model("vacuum", 0.36, 0.40, 0.10)
def vacuum():
    """A round robot vacuum docked, its back to the charging dock: white shell over a dark band, bumper, LiDAR
    turret, three top buttons (one ringed by its LED), side brushes poking out at the front."""
    BODY, DOCK = M("Body", lin(0.93, 0.93, 0.92), 0.3), M("Dock", lin(0.86, 0.86, 0.85), 0.35)
    LED, DARK = M("Led", lin(0.3, 0.75, 1.0), 0.3, emit=4.0), M("Black", lin(0.05, 0.05, 0.055), 0.4)
    METAL = M("Metal", lin(0.75, 0.75, 0.76), 0.3, 0.3)
    C = (0, -0.23, 0)
    lathe([(0, 0.008), (0.155, 0.008), (0.165, 0.012), (0.168, 0.018), (0.168, 0.075), (0, 0.075)], DARK, C, 72)
    lathe([(0, 0.074), (0.169, 0.074), (0.17, 0.078), (0.167, 0.084), (0.158, 0.088), (0, 0.088)], BODY, C, 72)
    lathe([(0.168, 0.018), (0.1705, 0.018), (0.1715, 0.022), (0.1715, 0.068), (0.1705, 0.072), (0.168, 0.072)], BODY,
          C, 48, closed=True, arc=(195, 345))           # the bumper over the front half
    lathe([(0, 0.086), (0.041, 0.086), (0.041, 0.096), (0.039, 0.1), (0, 0.1)], BODY, (0, C[1] - 0.035, 0), 40)
    lathe([(0.04, 0.088), (0.0414, 0.088), (0.0414, 0.095), (0.04, 0.095)], DARK, (0, C[1] - 0.035, 0), 40, closed=True)
    box((-0.032, C[1] + 0.045, 0.0865), (0.032, C[1] + 0.067, 0.0895), DARK, 0.006)   # button strip behind the turret
    for x in (-0.019, 0, 0.019):
        lathe([(0, 0.088), (0.0065, 0.088), (0.0065, 0.0905), (0.005, 0.0915), (0, 0.0915)], BODY, (x, C[1] + 0.056, 0), 20)
    torus(0.0078, 0.0011, LED, (0, C[1] + 0.056, 0.0895), seg=24, mseg=6)
    for x in (-0.115, 0.115):
        rod((x - 0.01, C[1] + 0.01, 0.034), (x + 0.01, C[1] + 0.01, 0.034), 0.034, DARK, 24)   # wheels, mostly hidden
    rod((-0.006, C[1] - 0.13, 0.012), (0.006, C[1] - 0.13, 0.012), 0.012, DARK, 16)
    for s in (-1, 1):                                   # side brushes: hub and three tufts
        hub = Vector((s * 0.105, C[1] - 0.105, 0.005))
        rod(hub - Vector((0, 0, 0.003)), hub + Vector((0, 0, 0.003)), 0.011, DARK, 16)
        for k in range(3):
            t = radians(-15 + 120 * k) if s > 0 else radians(195 - 120 * k)
            rod(hub, hub + Vector((0.075 * cos(t), 0.075 * sin(t), -0.003)), 0.0028, DARK, 6, r1=0.0012)
    box((-0.085, -0.066, 0.0), (0.085, 0.0, 0.1), DOCK, 0.012)                # the dock
    box((-0.08, -0.09, 0), (0.08, -0.05, 0.006), DOCK, 0.003)
    box((-0.03, -0.0675, 0.05), (0.03, -0.062, 0.076), DARK, 0.003)
    box((-0.013, -0.058, 0.096), (0.013, -0.048, 0.1015), LED, 0.002)
    for x in (-0.03, 0.03):
        box((x - 0.008, -0.068, 0.014), (x + 0.008, -0.062, 0.028), METAL, 0.002)


# ---------------------------------------------------------------- outside
@model("bicycle", 1.70, 0.55, 1.00)
def bicycle():
    """An old step-through city bicycle on its rear stand: torus tyres, rims, 24 spokes a wheel, hubs, curved loop
    frame, fork, swept-back bars with grips, levers and a bell, sprung saddle, mudguards, rear rack, front wire basket,
    chainring, chain, cog, cranks and block pedals. Side profile along X, front wheel at +X."""
    FR, TY = M("Frame", lin(0.14, 0.32, 0.25), 0.4), M("Tyre", lin(0.05, 0.05, 0.05), 0.8)
    MT, ST = M("Metal", lin(0.78, 0.78, 0.8), 0.3, 0.35), M("Seat", lin(0.12, 0.08, 0.06), 0.6)
    YC, ZA, XR, XF = -0.275, 0.33, -0.5, 0.51
    v = lambda x, z, dy=0.0: (x, YC + dy, z)
    along_y = (pi / 2, 0, 0)
    for x in (XR, XF):                                  # wheels
        torus(0.311, 0.019, TY, v(x, ZA), along_y, 72, 12)
        lathe([(0.283, -0.009), (0.298, -0.011), (0.298, 0.011), (0.283, 0.009)], MT, v(x, ZA), 72, closed=True).rotation_euler = along_y
        rod(v(x, ZA, -0.05), v(x, ZA, 0.05), 0.006, MT, 12)
        rod(v(x, ZA, -0.035), v(x, ZA, 0.035), 0.016, MT, 20)
        for s in (-1, 1):
            rod(v(x, ZA, s * 0.03 - 0.002), v(x, ZA, s * 0.03 + 0.002), 0.027, MT, 24)
        for k in range(24):
            sd, b = (1 if k % 2 else -1), 2 * pi * k / 24
            rb = b + (0.3 if (k // 2) % 2 else -0.3)
            rod((x + 0.024 * cos(b), YC + sd * 0.03, ZA + 0.024 * sin(b)),
                (x + 0.284 * cos(rb), YC + sd * 0.004, ZA + 0.284 * sin(rb)), 0.0011, MT, 5)
    fender = [(0.341, -0.028), (0.347, -0.019), (0.35, 0), (0.347, 0.019), (0.341, 0.028), (0.3395, 0.0275),
              (0.3455, 0.018), (0.3485, 0), (0.3455, -0.018), (0.3395, -0.0275)]
    for x, arc in ((XR, (25, 195)), (XF, (-15, 150))):
        lathe(fender, FR, v(x, ZA), 40, closed=True, arc=arc).rotation_euler = along_y
        for t in arc:
            for s in (-1, 1):
                rod((x + 0.344 * cos(radians(t)), YC + s * 0.025, ZA + 0.344 * sin(radians(t))), v(x, ZA, s * 0.045), 0.0022, MT, 6)
    # frame
    rod(v(0.32, 0.85), v(0.37, 0.69), 0.019, FR, 20)                          # head tube
    for z in (0.85, 0.69):
        rod(v(0.32 + 0.05 * (0.85 - z) / 0.16, z - 0.006), v(0.32 + 0.05 * (0.85 - z) / 0.16, z + 0.006), 0.021, MT, 20)
    btube([v(0.35, 0.77), v(0.27, 0.64), v(0.17, 0.46), v(0.06, 0.33), v(-0.045, 0.29)], 0.016, FR)   # loop tubes
    btube([v(0.335, 0.81), v(0.22, 0.68), v(0.07, 0.56), v(-0.118, 0.52)], 0.012, FR)
    rod(v(-0.06, 0.29), v(-0.195, 0.785), 0.015, FR, 20)                      # seat tube
    rod(v(-0.06, 0.29, -0.035), v(-0.06, 0.29, 0.035), 0.021, FR, 20)         # bottom bracket
    for s in (-1, 1):
        rod(v(-0.06, 0.29, s * 0.025), v(XR, ZA, s * 0.052), 0.009, FR, 12)    # chain stays
        rod(v(-0.185, 0.76, s * 0.02), v(XR, ZA + 0.005, s * 0.052), 0.008, FR, 12)   # seat stays
        btube([v(0.372, 0.675, s * 0.032), v(0.42, 0.53, s * 0.042), v(0.462, 0.42, s * 0.046), v(XF, ZA, s * 0.046)], 0.011, FR)
    box((0.35, YC - 0.05, 0.665), (0.395, YC + 0.05, 0.685), FR, 0.006)       # fork crown
    rod(v(-0.195, 0.785), v(-0.212, 0.85), 0.0115, MT, 16)                    # seat post
    rod(v(0.32, 0.85), v(0.305, 0.95), 0.011, MT, 16)                         # quill stem
    rod(v(0.305, 0.955, -0.03), v(0.305, 0.955, 0.03), 0.014, MT, 16)
    for s in (-1, 1):                                   # swept-back bars, grips, levers, and a bell on the left
        bars = [(0.305, 0, 0.955), (0.29, 0.08, 0.958), (0.24, 0.17, 0.965), (0.17, 0.232, 0.97), (0.1, 0.252, 0.97), (0.05, 0.256, 0.968)]
        btube([v(x, z, s * y) for x, y, z in bars], 0.011, MT)
        btube([v(0.15, 0.97, s * 0.246), v(0.1, 0.97, s * 0.253), v(0.05, 0.968, s * 0.257)], 0.016, ST, resu=4)
        btube([v(0.19, 0.972, s * 0.212), v(0.15, 0.955, s * 0.232), v(0.08, 0.94, s * 0.24)], 0.004, MT, res=1)
    lathe([(0, 0), (0.025, 0), (0.026, 0.004), (0.022, 0.014), (0.012, 0.02), (0, 0.022)], MT, v(0.26, 0.973, 0.13), 32)
    # saddle on two springs and its rails
    secs = []
    for i in range(17):
        f = i / 16
        x = -0.115 - 0.24 * f
        w = 0.028 + 0.085 * smooth(0.25, 0.9, f) - 0.008 * smooth(0.9, 1.0, f)
        h = 0.032 + 0.016 * smooth(0.3, 0.9, f)
        secs.append([(x, YC + w * sgnpow(cos(2 * pi * j / 20), 0.55), 0.885 + h / 2 * sgnpow(sin(2 * pi * j / 20), 0.6)
                      + 0.006 * sin(pi * f)) for j in range(20)])
    loft(secs, ST, bevel=0.004)
    for s in (-1, 1):
        tube([(-0.31 + 0.013 * cos(t), YC + s * 0.05 + 0.013 * sin(t), 0.83 + 0.05 * t / (12 * pi)) for t in
              (12 * pi * k / 96 for k in range(97))], 0.0022, MT, res=0)
        btube([v(-0.31, 0.83, s * 0.05), v(-0.25, 0.842, s * 0.02), v(-0.212, 0.852), v(-0.14, 0.87, s * 0.008)], 0.003, MT, res=1)
    # drive train on the right (-Y) side
    ch = toothed(40, 0.093, 0.088, 0.072, 0.003, MT)
    ch.rotation_euler, ch.location = along_y, v(-0.06, 0.29, -0.055)
    for k in range(5):
        t = 2 * pi * k / 5 + 0.3
        bar(v(-0.06, 0.29, -0.055), v(-0.06 + 0.075 * cos(t), 0.29 + 0.075 * sin(t), -0.055), 0.012, 0.004, MT, side=(0, 1, 0))
    cg = toothed(14, 0.036, 0.032, 0.012, 0.003, MT)
    cg.rotation_euler, cg.location = along_y, v(XR, ZA, -0.055)
    c1, r1, c2, r2 = Vector((-0.06, 0.29)), 0.09, Vector((XR, ZA)), 0.034
    d = c2 - c1
    be, ga = atan2(d.y, d.x), acos((r1 - r2) / d.length)
    pts = [c1 + r1 * Vector((cos(t), sin(t))) for t in (be + ga + (2 * pi - 2 * ga) * k / 40 for k in range(41))]
    pts += [c2 + r2 * Vector((cos(t), sin(t))) for t in (be - ga + 2 * ga * k / 12 for k in range(13))]
    tube([v(p.x, p.y, -0.055) for p in pts], 0.003, MT, res=1, cyclic=True)
    for s, t in ((-1, radians(-40)), (1, radians(140))):
        pe = (-0.06 + 0.17 * cos(t), 0.29 + 0.17 * sin(t))
        bar(v(-0.06, 0.29, s * 0.062), v(pe[0], pe[1], s * 0.068), 0.02, 0.009, MT, side=(1, 0, 0), bevel=0.003)
        rod(v(pe[0], pe[1], s * 0.065), v(pe[0], pe[1], s * 0.17), 0.006, MT, 10)
        y0, y1 = sorted((YC + s * 0.08, YC + s * 0.165))
        box((pe[0] - 0.032, y0, pe[1] - 0.012), (pe[0] + 0.032, y1, pe[1] + 0.012), TY, 0.004)
    # rear rack, its struts, and the rear stand
    for s in (-1, 1):
        tube([v(-0.3, 0.73, s * 0.065), v(-0.78, 0.73, s * 0.065)], 0.005, MT)
        tube([v(-0.76, 0.73, s * 0.065), v(XR, ZA, s * 0.058)], 0.0045, MT)
        tube([v(-0.6, 0.73, s * 0.065), v(XR, ZA, s * 0.058)], 0.0045, MT)
        tube([v(-0.3, 0.73, s * 0.065), v(-0.23, 0.755, s * 0.025)], 0.0045, MT)
        tube([v(XR, ZA, s * 0.065), v(-0.64, 0.006, s * 0.095)], 0.008, MT, res=2)
    tube([v(-0.78, 0.73, -0.065), v(-0.8, 0.73, 0), v(-0.78, 0.73, 0.065)], 0.005, MT)
    for x in (-0.42, -0.55, -0.68):
        tube([v(x, 0.73, -0.065), v(x, 0.73, 0.065)], 0.004, MT)
    tube([v(-0.64, 0.006, -0.095), v(-0.64, 0.006, 0.095)], 0.008, MT, res=2)
    # front wire basket, on stays to the front axle and a bracket to the stem
    bx0, bx1, by, bz0, bz1 = 0.36, 0.64, 0.16, 0.71, 0.925
    rect = lambda z: [v(bx0, z, -by), v(bx1, z, -by), v(bx1, z, by), v(bx0, z, by)]
    tube(rect(bz1), 0.003, MT, cyclic=True, rad=0.03)
    tube(rect(bz0), 0.0025, MT, cyclic=True, rad=0.03)
    tube(rect((bz0 + bz1) / 2), 0.0018, MT, cyclic=True, rad=0.03)
    for i in range(1, 10):
        x = bx0 + (bx1 - bx0) * i / 10
        tube([v(x, bz0, -by), v(x, bz0, by)], 0.0018, MT, res=0)
        for s in (-1, 1):
            tube([v(x, bz0, s * by), v(x, bz1, s * by)], 0.0018, MT, res=0)
    for i in range(1, 11):
        y = -by + 2 * by * i / 11
        for x in (bx0, bx1):
            tube([v(x, bz0, y), v(x, bz1, y)], 0.0018, MT, res=0)
    for s in (-1, 1):
        tube([v(0.62, bz0, s * 0.1), v(XF, ZA + 0.01, s * 0.05)], 0.004, MT)
    tube([v(bx0, 0.9), v(0.31, 0.93)], 0.005, MT)


# ---------------------------------------------------------------- the cat
@model("cat", 0.45, 0.25, 0.22)
def cat():
    """A ginger tabby loafing: metaball body with haunches, shoulders, head with cheeks and muzzle, paw tips peeking out,
    the tail wrapped along its near side; ears, eyes with slit pupils, a pink nose; stripes and a cream chin and chest
    painted by face."""
    FUR, EYE = M("Fur", lin(0.86, 0.52, 0.22), 0.85), M("Eye", lin(0.78, 0.62, 0.16), 0.15)
    STRIPE, CREAM = M("Stripe", lin(0.66, 0.34, 0.12), 0.85), M("Cream", lin(0.96, 0.84, 0.66), 0.85)
    NOSE, PUPIL = M("Nose", lin(0.86, 0.52, 0.5), 0.5), M("Pupil", lin(0.02, 0.02, 0.02), 0.1)
    YC, PIV, PSI = -0.11, Vector((0.1, 0, 0.13)), radians(-22)
    yaw = Quaternion((0, 0, 1), PSI)
    head = lambda p: PIV + yaw @ (Vector(p) - PIV)      # head frame -> body frame
    unhead = lambda p: PIV + yaw.inverted() @ (Vector(p) - PIV)
    mb = bpy.data.metaballs.new("cat")
    mb.resolution = mb.render_resolution = 0.006
    mbo = link(mb)

    def el(co, semi, rot=None):
        e = mb.elements.new(type="ELLIPSOID")
        r = max(semi)
        e.co, e.radius = co, r / 0.575
        e.size_x, e.size_y, e.size_z = (s / r for s in semi)
        if rot:
            e.rotation = rot
    for co, semi in (((-0.142, 0, 0.078), (0.085, 0.09, 0.08)), ((-0.045, 0, 0.088), (0.1, 0.088, 0.085)),
                     ((0.05, 0, 0.082), (0.065, 0.08, 0.078)), ((0.095, 0, 0.13), (0.045, 0.05, 0.05))):
        el(co, semi)
    for s in (-1, 1):
        el((-0.147, s * 0.058, 0.062), (0.07, 0.045, 0.058))      # haunches
        el((0.055, s * 0.042, 0.125), (0.04, 0.03, 0.03))         # shoulder blades
        el((0.115, s * 0.03, 0.015), (0.03, 0.019, 0.014))        # paw tips
    for co, semi in (((0.145, 0, 0.158), (0.05, 0.053, 0.046)), ((0.19, 0, 0.135), (0.02, 0.024, 0.017)),
                     ((0.18, 0, 0.121), (0.018, 0.016, 0.012))) + tuple(((0.163, s * 0.03, 0.14), (0.03, 0.027, 0.025)) for s in (-1, 1)):
        el(head(co), semi, yaw)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg))
    bpy.data.objects.remove(mbo)
    bm = bmesh.new()
    bm.from_mesh(me)
    for v_ in bm.verts:
        v_.co.z = max(v_.co.z, 0.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    for f in bm.faces:                                  # paint: 0 fur, 1 stripe, 2 cream
        c, n = f.calc_center_median(), f.normal
        h = unhead(c)
        k = 0
        if c.z > 0.035 and c.x < 0.075 and sin(2 * pi * (c.x + 0.12 * (0.17 - c.z) + 0.006 * sin(60 * c.z + 25 * c.y)) / 0.032) > 0.5:
            k = 1
        if abs(c.y) < 0.012 and c.z > 0.13 and c.x < 0.075:
            k = 1
        if h.x > 0.115 and h.z > 0.17 and sin(2 * pi * h.y / 0.014) > 0.3 and abs(h.y) < 0.02:
            k = 1
        if (h.x > 0.165 and h.z < 0.142 and abs(h.y) < 0.032) or (c.x > 0.08 and c.z < 0.12 and n.x > 0.25) or (c.z < 0.03 and c.x > 0.08):
            k = 2
        f.material_index = k
    me.materials.clear()
    for m in (FUR, STRIPE, CREAM):
        me.materials.append(m)
    bm.to_mesh(me)
    bm.free()
    keep(link(me), None)

    def hit(origin, dirn):
        p, n, _, _ = tree.ray_cast(Vector(origin), Vector(dirn).normalized())
        return p, n
    for s in (-1, 1):                                   # ears: flattened cones, pink inside
        p, n = hit(head((0.13, s * 0.032, 0.4)), (0, 0, -1))
        for r1, dep, sc, off, m in ((0.023, 0.041, 0.45, 0.0, FUR), (0.0165, 0.03, 0.3, 0.0055, NOSE)):
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=r1, radius2=0.0015, depth=dep)
            e_ = active(m)
            e_.scale = (sc, 1, 1)
            e_.rotation_euler = (radians(-18 * s), radians(-12), PSI)
            e_.location = p + yaw @ Vector((off, 0, dep / 2 - 0.007 - (0.002 if m is NOSE else 0)))
    for s in (-1, 1):                                   # eyes and pupils
        gaze = yaw @ Vector((cos(radians(14)), s * sin(radians(14)), 0.05))
        p, n = hit(head((0.155, s * 0.023, 0.16)) + gaze * 0.2, -gaze)
        ball(0.0105, p - n * 0.006, EYE, (1, 1, 0.82), 20, 10)
        pu = ball(1.0, p + n * 0.0038, PUPIL, (0.0016, 0.0024, 0.0072), 12, 8)
        pu.rotation_mode = "QUATERNION"
        pu.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(Vector((n.x, n.y, 0)))
    p, n = hit(head((0.3, 0, 0.145)), yaw @ Vector((-1, 0, 0)))
    nz = ball(1.0, p - n * 0.0012, NOSE, (0.0045, 0.0068, 0.0042), 12, 8)
    nz.rotation_euler = (0, 0, PSI)
    # the tail, wrapped along the near side, ringed
    ctrl = [Vector(c) for c in ((-0.175, 0.02, 0.04), (-0.217, -0.03, 0.025), (-0.195, -0.09, 0.018),
                                (-0.11, -0.114, 0.0165), (-0.02, -0.117, 0.016), (0.06, -0.107, 0.016), (0.1, -0.09, 0.0165))]
    path = []
    for i in range(len(ctrl) - 1):                      # Catmull-Rom through the control points
        p0, p1, p2, p3 = ctrl[max(i - 1, 0)], ctrl[i], ctrl[i + 1], ctrl[min(i + 2, len(ctrl) - 1)]
        for k in range(8):
            t = k / 8
            path.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    path.append(ctrl[-1])
    N = len(path)
    rad = lambda i: 0.0175 - 0.0065 * i / (N - 1)
    seg = 7
    for k in range(seg):
        i0, i1 = k * (N - 1) // seg, (k + 1) * (N - 1) // seg
        pts = [(p.x, p.y, max(p.z, rad(i))) for i, p in enumerate(path[i0:i1 + 1], i0)]
        tube(pts, 0.0175, STRIPE if k % 2 else FUR, res=3, radii=[rad(i) / 0.0175 for i in range(i0, i1 + 1)],
             caps=(k == seg - 1))
    for o_ in made:
        o_.location.y += YC


# ---------------------------------------------------------------- shelves
@model("book_row", 0.40, 0.22, 0.28)
def book_row():
    """Fourteen books in a row, spines out: hardbacks with boards, rounded spines and a page block between, paperbacks
    with the pages showing on top; the last one leans on the rest."""
    B = [M("Book1", lin(0.55, 0.16, 0.14), 0.6), M("Book2", lin(0.14, 0.18, 0.32), 0.6),
         M("Book3", lin(0.15, 0.3, 0.2), 0.6), M("Book4", lin(0.72, 0.55, 0.22), 0.6)]
    PAGE = M("Page", lin(0.9, 0.87, 0.78), 0.85)
    yf = -0.22

    def book(t, h, d, hard, col, label):
        i0 = len(made)
        if hard:
            box((0, yf + 0.004, 0), (0.0025, yf + d, h), col, 0.0008)
            box((t - 0.0025, yf + 0.004, 0), (t, yf + d, h), col, 0.0008)
            box((0.0025, yf + 0.004, 0.003), (t - 0.0025, yf + d - 0.003, h - 0.003), PAGE)
            for z0, z1, m, g in ((0, h, col, 0), (0.7 * h, 0.7 * h + 0.03, PAGE, 0.0006)) if label else ((0, h, col, 0),):
                bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=t / 2 + g, depth=z1 - z0, location=(t / 2, yf + 0.006, (z0 + z1) / 2))
                active(m).scale = (1, (0.006 + g) / (t / 2 + g), 1)
        else:
            box((0, yf, 0), (t, yf + d - 0.002, h), col, 0.0012)
            box((0.0007, yf + 0.0015, 0.0006), (t - 0.0007, yf + d, h + 0.0004), PAGE)
            if label:
                box((-0.0003, yf - 0.0003, 0.68 * h), (t + 0.0003, yf + 0.01, 0.68 * h + 0.025), PAGE)
        return made[i0:]
    books = [(0.028, 0.26, 0.2, 1, 0), (0.02, 0.23, 0.16, 0, 3), (0.036, 0.28, 0.22, 1, 1), (0.017, 0.21, 0.14, 0, 2),
             (0.025, 0.245, 0.18, 1, 3), (0.032, 0.27, 0.21, 1, 2), (0.016, 0.205, 0.14, 0, 0), (0.022, 0.225, 0.155, 0, 1),
             (0.04, 0.275, 0.215, 1, 0), (0.018, 0.215, 0.145, 0, 3), (0.026, 0.25, 0.19, 1, 1), (0.021, 0.235, 0.16, 0, 2),
             (0.019, 0.24, 0.17, 1, 3)]
    x = 0.0
    for i, (t, h, d, hard, c) in enumerate(books):
        place(book(t, h, d, hard, B[c], i % 3 == 0), (x, 0, 0))
        x += t + 0.0008
    th = radians(13)
    place(book(0.02, 0.21, 0.15, 0, B[1], True), (x + 0.21 * sin(th) + 0.0005, 0, 0), euler=(0, -th, 0))


@model("box_row", 0.40, 0.30, 0.20)
def box_row():
    """Three product boxes side by side, pushed to the back: folded top flaps meeting at a seam, a label on each front."""
    BOX, LABEL = M("Box", lin(0.66, 0.5, 0.33), 0.85), M("Label", lin(0.93, 0.92, 0.88), 0.6)
    x = -0.2
    for k, (w, d, h) in enumerate(((0.135, 0.30, 0.2), (0.12, 0.255, 0.155), (0.135, 0.28, 0.178))):
        x0, x1, xm = x, x + w, x + w / 2
        box((x0, -d, 0), (x1, 0, h - 0.003), BOX, 0.002)
        box((x0 + 0.0005, -d + 0.0005, h - 0.0035), (xm - 0.001, -0.0005, h - 0.0008), BOX, 0.001)
        xi, xo, y0, y1, z0, lift = xm + 0.001, x1 - 0.0005, -d + 0.0005, -0.0005, h - 0.0035, 0.0015 + 0.0015 * k
        hexa([(xi, y0, z0 + lift), (xo, y0, z0), (xo, y1, z0), (xi, y1, z0 + lift),
              (xi, y0, z0 + lift + 0.0027), (xo, y0, z0 + 0.0027), (xo, y1, z0 + 0.0027), (xi, y1, z0 + lift + 0.0027)],
             BOX, 0.001)                                 # right flap, sprung up a little at the seam
        plane_uv(x0 + 0.12 * w, x1 - 0.12 * w, 0.25 * h, 0.75 * h, -d - 0.0006, LABEL)
        x = x1 + 0.005


@model("alarm_clock", 0.12, 0.07, 0.11)
def alarm_clock():
    """A twin-bell wind-up alarm clock: round case on two legs, chrome bezel round a printed dial with hands, two
    bells and the hammer between them, winding keys at the back."""
    BODY, DIAL = M("Body", lin(0.72, 0.12, 0.1), 0.35), M("Dial", lin(0.95, 0.94, 0.9), 0.5)
    METAL, HAND = M("Metal", lin(0.8, 0.8, 0.82), 0.25, 0.35), M("Hands", lin(0.05, 0.05, 0.05), 0.4)
    yb, zc = -0.018, 0.053
    ym = yb - 0.023
    lathe([(0, 0), (0.034, 0), (0.0378, 0.004), (0.038, 0.01), (0.038, 0.042), (0.0368, 0.046), (0.0315, 0.046),
           (0.0315, 0.042), (0, 0.042)], BODY, (0, yb, zc), 48).rotation_euler = (pi / 2, 0, 0)
    lathe([(0.03, 0.045), (0.0375, 0.045), (0.0385, 0.048), (0.036, 0.0515), (0.0315, 0.0515), (0.03, 0.049)], METAL,
          (0, yb, zc), 48, closed=True).rotation_euler = (pi / 2, 0, 0)
    yd = yb - 0.0422
    disc_uv(0, zc, 0.0315, yd, DIAL)
    for ang, ln, w, dy in ((radians(150), 0.016, 0.0028, 0.0008), (radians(30), 0.025, 0.002, 0.0016)):   # ten past ten
        bar((0, yd - dy, zc), (ln * cos(ang), yd - dy, zc + ln * sin(ang)), w, 0.0006, HAND, side=(0, 1, 0))
    rod((0, yd + 0.001, zc), (0, yd - 0.0028, zc), 0.0025, METAL, 12)
    for s in (-1, 1):                                   # bells on their posts, mouths to the case
        t = radians(90 - 50 * s)
        ax = Vector((cos(t), 0, sin(t)))
        c = Vector((0, ym, zc)) + ax * 0.048
        rod(c - ax * 0.014, c + ax * 0.013, 0.0022, METAL, 8)
        lathe([(0, 0.011), (0.02, 0.003), (0.0235, 0.0), (0.025, 0.0015), (0.0245, 0.006), (0.019, 0.0115), (0.009, 0.0145),
               (0, 0.015)], METAL, c, 32).rotation_euler = (0, radians(50 * s), 0)
        rod((s * 0.019, ym, zc - 0.033), (s * 0.03, ym, 0.004), 0.0022, METAL, 8)   # legs and their ball feet
        ball(0.004, (s * 0.03, ym, 0.004), METAL, seg=12, rings=8)
        rod((s * 0.015, yb, zc), (s * 0.015, -0.004, zc), 0.0028, METAL, 10)        # winding keys
        box((s * 0.015 - 0.008, -0.004, zc - 0.0045), (s * 0.015 + 0.008, -0.001, zc + 0.0045), METAL, 0.001)
    rod((0, ym, zc + 0.036), (0, ym, zc + 0.052), 0.0018, METAL, 8)               # hammer
    ball(0.0035, (0, ym, zc + 0.0525), METAL, seg=12, rings=8)


@model("toothbrush_cup", 0.08, 0.08, 0.20)
def toothbrush_cup():
    """A plastic tumbler with two toothbrushes and a squeezed toothpaste tube leaning in it."""
    CUP, B1 = M("Cup", lin(0.8, 0.86, 0.84), 0.35), M("Brush1", lin(0.2, 0.45, 0.8), 0.35)
    B2, TUBE = M("Brush2", lin(0.3, 0.7, 0.45), 0.35), M("Tube", lin(0.93, 0.93, 0.92), 0.4)
    BR, CAP = M("Bristle", lin(0.95, 0.95, 0.95), 0.8), M("Cap", lin(0.82, 0.14, 0.14), 0.4)
    C = Vector((0, -0.04, 0))
    lathe([(0, 0.0), (0.031, 0.0), (0.033, 0.003), (0.039, 0.105), (0.0394, 0.11), (0.0376, 0.111), (0.036, 0.106),
           (0.0305, 0.006), (0, 0.005)], CUP, C, 40)

    def tilt(az, ang, spin=0.0):
        return Quaternion((-sin(radians(az)), cos(radians(az)), 0), radians(ang)) @ Quaternion((0, 0, 1), radians(spin))

    def brush(m, L=0.195):
        i0 = len(made)
        secs = []
        for s in [k / 30 for k in range(31)]:
            z = s * L
            w = interp([(0, 0.0115), (0.35, 0.0135), (0.7, 0.0085), (0.78, 0.0055), (0.84, 0.0105), (1.0, 0.0095)], s)
            t = interp([(0, 0.008), (0.45, 0.0095), (0.76, 0.0048), (1.0, 0.005)], s)
            secs.append([(w / 2 * sgnpow(cos(2 * pi * j / 12), 0.6), t / 2 * sgnpow(sin(2 * pi * j / 12), 0.6), z) for j in range(12)])
        loft(secs, m, bevel=0.0008)
        box((-0.0045, -0.0025 - 0.011, L - 0.033), (0.0045, -0.0022, L - 0.004), BR, 0.0015)
        return made[i0:]
    place(brush(B1), C + Vector((-0.012, 0.006, 0.005)), quat=tilt(150, 7, 60))       # bristles to the middle
    place(brush(B2), C + Vector((0.004, 0.012, 0.005)), quat=tilt(60, 8, 330))
    i0 = len(made)                                      # the tube, cap down, crimped end up, squeezed in the middle
    secs = []
    for s in [k / 28 for k in range(29)]:
        z = 0.012 + 0.13 * s
        aw = interp([(0, 0.0085), (0.06, 0.015), (0.55, 0.02), (0.88, 0.0225), (1.0, 0.023)], s)
        bt = interp([(0, 0.0085), (0.06, 0.0145), (0.55, 0.008), (0.88, 0.0035), (0.94, 0.0011), (1.0, 0.001)], s)
        bt *= 1 - 0.35 * exp(-((s - 0.38) / 0.07) ** 2)
        ex = 1.0 - 0.45 * s
        secs.append([(aw * sgnpow(cos(2 * pi * j / 16), ex), bt * sgnpow(sin(2 * pi * j / 16), ex)
                      + 0.0015 * sin(9 * s) * (s > 0.1), z) for j in range(16)])
    loft(secs, TUBE, bevel=0.0006)
    lathe([(0, 0), (0.0095, 0), (0.0095, 0.012), (0.007, 0.0125), (0, 0.0125)], CAP, (0, 0, 0), 24)
    place(made[i0:], C + Vector((0.006, -0.008, 0.006)), quat=tilt(300, 6, 30))


@model("suitcase", 0.70, 0.45, 0.28)
def suitcase():
    """A hard-shell suitcase lying on its back: two ribbed shells and the zip band between, spinner wheels on the bottom
    end, the trolley grip and the carry handle on the top end, a side handle and a lock on the near side."""
    SHELL, TRIM = M("Shell", lin(0.16, 0.32, 0.6), 0.3), M("Trim", lin(0.1, 0.1, 0.11), 0.5)
    W, L0, L1 = 0.216, -0.3, 0.332
    C = -W
    box((L0, C - W, 0.0), (L1, C + W, 0.137), SHELL, 0.035, 4)
    box((L0, C - W, 0.143), (L1, C + W, 0.276), SHELL, 0.035, 4)
    box((L0 + 0.003, C - W + 0.003, 0.128), (L1 - 0.003, C + W - 0.003, 0.152), TRIM, 0.022, 3)
    for y in (-0.13, -0.065, 0, 0.065, 0.13):
        box((L0 + 0.06, C + y - 0.01, 0.272), (L1 - 0.06, C + y + 0.01, 0.28), SHELL, 0.004)
    for y in (C - 0.17, C + 0.17):
        for z in (0.05, 0.226):
            box((L0 - 0.022, y - 0.026, z - 0.026), (L0 + 0.01, y + 0.026, z + 0.026), TRIM, 0.008)
            for s in (-1, 1):
                rod((L0 - 0.028, y + s * 0.011 - 0.005, z), (L0 - 0.028, y + s * 0.011 + 0.005, z), 0.022, TRIM, 20, bevel=0.002)
    box((L1 - 0.004, C - 0.13, 0.04), (L1 + 0.016, C + 0.13, 0.075), TRIM, 0.008)     # trolley grip
    for y in (C - 0.12, C + 0.12):
        box((L1 - 0.004, y - 0.012, 0.035), (L1 + 0.01, y + 0.012, 0.08), TRIM, 0.004)
    box((L1 - 0.004, C - 0.07, 0.19), (L1 + 0.018, C + 0.07, 0.225), TRIM, 0.008)     # carry handle
    box((-0.07, C - W - 0.018, 0.19), (0.07, C - W + 0.004, 0.225), TRIM, 0.008)      # side handle
    box((0.17, C - W - 0.007, 0.125), (0.23, C - W + 0.004, 0.155), TRIM, 0.003)      # lock
    for z in (0.135, 0.145):                            # zip pulls
        box((L1 - 0.002, C + 0.15 - 0.006, z - 0.003), (L1 + 0.012, C + 0.15 + 0.006, z + 0.003), TRIM, 0.002)


@model("clothes_pile", 0.40, 0.40, 0.14)
def clothes_pile():
    """Three folded things in a soft heap: a towel folded in four on the floor, jeans folded on it askew, a shirt folded
    on top with its collar, placket, buttons and pocket. Each is the end profile of folded cloth (layers joined by round
    folds) skinned along its length, then let down onto what is under it so the overhangs droop."""
    SHIRT, JEANS = M("Cloth1", lin(0.62, 0.74, 0.86), 0.85), M("Cloth2", lin(0.2, 0.28, 0.45), 0.85)
    TOWEL, BTN = M("Cloth3", lin(0.86, 0.62, 0.36), 0.95), M("Button", lin(0.92, 0.9, 0.85), 0.4)
    YC, G = -0.2, 0.0012                                # pile centre, air between layers
    tops = []                                           # height over the floor of each thing already down

    def under(x, y, k):
        return max([0.0] + [f(x, y) for f in tops[:k]])

    def garment(cx, cy, ang, a, L, n, t, m, puff):
        """n layers t thick, folded round at u = +-a in turn, L long along w; returns (u, w, z) -> world point."""
        k, ca, sa = len(tops), cos(radians(ang)), sin(radians(ang))
        T, R = n * (t + G), (t + G) / 2

        def bulge(u, w):
            return 1 + puff * max(0.0, 1 - (u / a) ** 2) * max(0.0, 1 - (2 * w / L) ** 2)

        def at(u, w, z):
            x, y = cx + u * ca - w * sa, cy + u * sa + w * ca
            lump = 0.0012 * sin(37 * x + 11 * y) * sin(23 * y - 29 * x) * min(1.0, z / t)
            return Vector((x, YC + y, under(x, y, k) + z * bulge(u, w) + lump))
        line = []                                       # the profile's centre line, bottom layer first
        for i in range(n):
            zi, s = t / 2 + i * (t + G), 1 if i % 2 == 0 else -1
            line += [(-s * a * (1 - 2 * j / 12), zi) for j in range(13)]
            if i < n - 1:
                line += [(s * (a + R * cos(th)), zi + R + R * sin(th)) for th in (pi * (j / 6 - 0.5) for j in range(1, 6))]
        side = []
        for j, (u, z) in enumerate(line):
            (u0, z0), (u1, z1) = line[max(j - 1, 0)], line[min(j + 1, len(line) - 1)]
            d = Vector((u1 - u0, z1 - z0)).normalized()
            side.append((u, z, -d.y, d.x))
        prof = [(u + nu * t / 2, z + nz * t / 2) for u, z, nu, nz in side] + \
               [(u - nu * t / 2, z - nz * t / 2) for u, z, nu, nz in reversed(side)]
        secs = []
        for i in range(23):
            w = -L / 2 * cos(pi * i / 22)               # closer sections at the ends, where the fold rounds over
            e = max(0.0, (abs(w) - (L / 2 - T / 2)) / (T / 2))
            r = max(0.25, sqrt(max(0.0, 1 - e * e)))
            secs.append([at(u * (0.985 + 0.015 * r), w, T / 2 + (z - T / 2) * r) for u, z in prof])
        loft(secs, m)

        def top(x, y):
            u, w = (x - cx) * ca + (y - cy) * sa, -(x - cx) * sa + (y - cy) * ca
            qx, qy = abs(u) - a - t / 2, abs(w) - L / 2
            dd = sqrt(max(qx, 0) ** 2 + max(qy, 0) ** 2) + min(max(qx, qy), 0)
            return under(x, y, k) + T * bulge(u, w) * smooth(0.05, -0.005, dd)
        tops.append(top)
        return at, T - G

    def patch(at, uc, hw, w0, w1, z0, h, m, point=0.0):
        """A raised cloth patch on a top layer (pocket, placket), pointed toward w0 by `point`."""
        secs = []
        for i in range(9):
            f = i / 8
            q = hw * (1 - point * max(0.0, 1 - f / 0.3))
            w = w0 + (w1 - w0) * f
            secs.append([at(uc - q, w, z0 - 0.0006), at(uc + q, w, z0 - 0.0006), at(uc + q, w, z0 + h), at(uc - q, w, z0 + h)])
        loft(secs, m, bevel=0.0006, segs=2)
    garment(0.0, -0.02, 12, 0.155, 0.30, 4, 0.0105, TOWEL, 0.2)
    at, z0 = garment(0.03, 0.03, -55, 0.085, 0.32, 4, 0.008, JEANS, 0.15)
    patch(at, 0.0, 0.058, -0.01, 0.12, z0, 0.0018, JEANS, 0.45)            # the back pocket
    at, z0 = garment(0.0, 0.0, 15, 0.1, 0.27, 3, 0.0075, SHIRT, 0.15)
    wc = 0.08
    tube([at(0.055 * sin(th), wc - 0.032 * cos(th), z0 + 0.0085) for th in (radians(25 + 310 * j / 30) for j in range(31))],
         0.0088, SHIRT, res=2)                          # the collar, open at the front
    patch(at, 0.0, 0.011, -0.118, wc - 0.034, z0, 0.0015, SHIRT)           # placket
    patch(at, 0.048, 0.022, -0.025, 0.03, z0, 0.0012, SHIRT, 0.3)          # chest pocket
    for w in (0.03, -0.01, -0.05, -0.09):
        rod(at(0, w, z0 + 0.001), at(0, w, z0 + 0.0038), 0.0042, BTN, 12, bevel=0.0006)


@model("sleeve", 0.03, 0.14, 0.30)
def sleeve():
    """A shirt sleeve hanging out of a shut wardrobe door: a flattened cloth tube, pinched flat and straight at the top,
    soft folds down its length, a buttoned cuff at the bottom. Flat faces to +-X, its width out from the door along -Y."""
    CLOTH, BTN = M("Cloth", lin(0.7, 0.12, 0.12), 0.85), M("Button", lin(0.92, 0.9, 0.85), 0.4)

    def sec(s, grow=0.0):
        z = 0.3 * (1 - s)
        w = interp([(0, 0.136), (0.8, 0.112), (1.0, 0.11)], s) + grow
        t = interp([(0, 0.004), (0.25, 0.016), (0.8, 0.021), (1.0, 0.022)], s) + grow
        yc, xc = -w / 2 - 0.001 + 0.003 * sin(pi * s), 0.0035 * sin(pi * s * 1.1)
        pts = []
        for j in range(24):
            a_ = 2 * pi * j / 24
            y = yc + w / 2 * sgnpow(sin(a_), 0.45)
            fold = 0.0028 * sin(2 * pi * (s * 3.2 + (y - yc) / w * 0.8)) * smooth(0.0, 0.15, s)
            pts.append((xc + t / 2 * sgnpow(cos(a_), 0.8) + fold, y, z))
        return pts
    solidify(loft([sec(1 - k / 40) for k in range(41)], CLOTH, caps=False, recalc=False), 0.0015, -1)
    solidify(loft([sec(1 - 0.17 * k / 8, 0.0035) for k in range(9)], CLOTH, caps=False, recalc=False), 0.0015, -1)
    p = sec(0.92, 0.0035)[12]                           # a button on the cuff, on the -X face near its outer edge
    rod((p[0] - 0.0005, p[1] - 0.035, p[2]), (p[0] - 0.0028, p[1] - 0.035, p[2]), 0.0055, BTN, 16, bevel=0.0008)


# ---------------------------------------------------------------- run
for name, (fn, W, D, H) in MODELS.items():
    if ONLY and name not in ONLY:
        continue
    reset()
    ORDER.clear()
    fn()
    save("lsw_" + name, W, D, H)
