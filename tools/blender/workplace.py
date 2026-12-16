"""The workplace family: an SCDF ambulance's fit-out, an A&E department, a nursing home, a government service centre,
an office, a server room, an AI lab, a basement warehouse and a funeral parlour's farewell suite.
Ambulance lockers, drawer bank, oxygen cylinders, squad bench, defibrillator, crash cart, supply cabinet, ventilator,
bedhead trunking, radio charger, water dispenser, leaflet rack, microwave, forklift, loaded pallet, roller shutter,
longspan shelving, CRAC unit, gas-suppression cylinder, guestbook lectern, floor lamp, blood-pressure kiosk, mesh fence,
ESD workbench, handrail, room-booking panel, robot charging dock and a coffee machine.
Metres, back on the wall at y = 0, front on -Y (UE +Y, "N"), bottom at z = 0, centred on x (free-standing round things:
their box centred on x, spanning y in [-D, 0]). One glTF per model in OUT_DIR/lsw_<name>/. Material names are the slots
the game recolours.
Run: blender -b --factory-startup --python tools/blender/workplace.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os
from math import radians, sin, cos, tan, atan2, sqrt, pi
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, made, export

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
ONLY = set(n.replace("lsw_", "") for n in ARGS[1].split(",")) if len(ARGS) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear


# ---- parts -------------------------------------------------------------------------------------------------------
def bev(o, w, segs=3):
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments, m.limit_method = w, segs, "ANGLE"
    return o


def cyl(r, p0, p1, m, verts=24, bevel=0.0, r2=None):
    """A cylinder (a cone if r2 is given, r at p0) from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rot = d.to_track_quat("Z", "Y").to_euler()
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d.length, location=(p0 + p1) / 2,
                                        rotation=rot)
    return active(m, bevel)


def ball(r, p, m, segs=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=r, location=p)
    return active(m)


def mesh_obj(bm, m, bevel=0.0, solidify=0.0):
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    if solidify:   # centred on the sheet, so a skin's thickness doesn't push the model's box out
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset = solidify, 0.0
    return keep(o, m, bevel)


def solid(poly, vec, m, bevel=0.0):
    """The polygon poly (3D points, in order) swept along vec: a prism."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(p) for p in poly])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=Vector(vec), verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m, bevel)


def xprism(yz, x0, x1, m, bevel=0.0):
    """An outline in (y, z) swept along x from x0 to x1."""
    return solid([(x0, y, z) for y, z in yz], (x1 - x0, 0, 0), m, bevel)


def zprism(xy, z0, z1, m, bevel=0.0):
    return solid([(x, y, z0) for x, y in xy], (0, 0, z1 - z0), m, bevel)


def ribbon(pts, wvec, m, thick=0.002, closed=False, bevel=0.0):
    """A sheet swept from the polyline pts along wvec (a strap, a belt, a slatted curtain)."""
    bm = bmesh.new()
    a = [bm.verts.new(p) for p in pts]
    b = [bm.verts.new(Vector(p) + Vector(wvec)) for p in pts]
    n = len(pts)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return mesh_obj(bm, m, bevel, thick)


def fillet_path(pts, fillet):
    pts = [Vector(p) for p in pts]
    n, path = len(pts), []
    for i, p in enumerate(pts):
        if fillet and 0 < i < n - 1:
            a, b = pts[i - 1], pts[i + 1]
            u, v = a - p, b - p
            ang = u.angle(v)
            if ang < pi - 1e-3:
                t = min(fillet / tan(ang / 2), u.length / 2, v.length / 2)
                t1, t2 = p + u.normalized() * t, p + v.normalized() * t
                path += [(1 - s) ** 2 * t1 + 2 * s * (1 - s) * p + s * s * t2 for s in (k / 6 for k in range(7))]
                continue
        path.append(p)
    return path


def pipe(pts, r, m, fillet=0.0, closed=False, sides=12):
    """A round tube along the polyline pts, its corners bent to radius ~fillet, its open ends capped."""
    path = fillet_path(pts, 0.0 if closed else fillet)
    cu = bpy.data.curves.new("pipe", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, max(0, sides // 2 - 2), True
    sp = cu.splines.new("POLY")
    sp.points.add(len(path) - 1)
    for q, c in zip(sp.points, path):
        q.co = (*c, 1)
    sp.use_cyclic_u = closed
    co = bpy.data.objects.new("pipe", cu)
    bpy.context.collection.objects.link(co)
    me = bpy.data.meshes.new_from_object(co.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(co)
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m)


def sweep(pts, r, m, sides=8, step=0.005, amp=0.0, pitch=0.012, fillet=0.0):
    """A tube along pts (corners bent to ~fillet), resampled every step; amp > 0 corrugates it (a breathing hose)."""
    P = fillet_path(pts, fillet)
    P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).length > 1e-7]
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    n = max(2, int(L[-1] / step) + 1)
    Q, S, j = [], [], 0
    for i in range(n):
        s = L[-1] * i / (n - 1)
        while j < len(P) - 2 and L[j + 1] < s:
            j += 1
        t = (s - L[j]) / max(L[j + 1] - L[j], 1e-9)
        Q.append(P[j].lerp(P[j + 1], min(max(t, 0), 1)))
        S.append(s)
    T = [(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]).normalized() for i in range(n)]
    N = T[0].orthogonal().normalized()
    bm = bmesh.new()
    rings = []
    for i in range(n):
        if i:
            N = T[i - 1].rotation_difference(T[i]) @ N
            N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N)
        rr = r * (1 + amp * sin(2 * pi * S[i] / pitch))
        rings.append([bm.verts.new(Q[i] + (N * cos(2 * pi * k / sides) + B * sin(2 * pi * k / sides)) * rr)
                      for k in range(sides)])
    for A, Bv in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((A[k], A[(k + 1) % sides], Bv[(k + 1) % sides], Bv[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m)


def helix(c, R, z0, z1, turns, axis="z", phase=0.0, n=12):
    """Points of a coil round c: about the vertical (axis z) from z0 to z1, or along x or y (z0/z1 are x or y)."""
    pts = []
    for k in range(int(turns * n) + 1):
        a, t = phase + 2 * pi * k / n, k / (turns * n)
        h = z0 + (z1 - z0) * t
        if axis == "z":
            pts.append((c[0] + R * cos(a), c[1] + R * sin(a), h))
        elif axis == "y":
            pts.append((c[0] + R * cos(a), h, c[2] + R * sin(a)))
        else:
            pts.append((h, c[1] + R * cos(a), c[2] + R * sin(a)))
    return pts


def lathe(prof, m, at=(0, 0, 0), steps=32, arc=None, bevel=0.0, solidify=0.0):
    """Spin an (r, z) profile round the vertical through at; arc = (a0, a1) radians spins only that part (open)."""
    full = arc is None
    a0, a1 = arc or (0.0, 2 * pi)
    n = steps if full else steps + 1
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-7:
            v = bm.verts.new((at[0], at[1], at[2] + z))
            rings.append([v] * n)
        else:
            rings.append([bm.verts.new((at[0] + r * cos(a), at[1] + r * sin(a), at[2] + z))
                          for a in (a0 + (a1 - a0) * k / steps for k in range(n))])
    for A, B in zip(rings, rings[1:]):
        for k in range(steps):
            k2 = (k + 1) % n if full else k + 1
            vs = list(dict.fromkeys((A[k], A[k2], B[k2], B[k])))
            if len(vs) >= 3:
                bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m, bevel, solidify)


def rrect(x0, x1, y0, y1, rad, seg=4):
    """A rounded rectangle's outline (2D, counter-clockwise)."""
    pts = []
    for cx, cy, a0 in ((x1 - rad, y1 - rad, 0), (x0 + rad, y1 - rad, 90), (x0 + rad, y0 + rad, 180), (x1 - rad, y0 + rad, 270)):
        pts += [(cx + rad * cos(radians(a0 + 90 * k / seg)), cy + rad * sin(radians(a0 + 90 * k / seg))) for k in range(seg + 1)]
    return pts


def screen_front(x0, x1, z0, z1, y, m):
    """A plane facing -Y at y, UV 0..1 over it, u along +X, v up (the game puts an image on it)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(radians(90), 0, 0))
    o = bpy.context.object
    o.scale = (x1 - x0, z1 - z0, 1)
    o.data.materials.append(m)
    made.append(o)
    return o


def screen(x0, x1, y0, y1, m, z=0.0):
    """A flat plane in the XY plane (UV 0..1, u along +X, v along +Y), facing +Z; place() tilts it up to face -Y."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, z))
    o = bpy.context.object
    o.scale = (x1 - x0, y1 - y0, 1)
    o.data.materials.append(m)
    made.append(o)
    return o


def place(objs, loc=(0, 0, 0), rz=0.0, rx=0.0, ry=0.0):
    """Turn a group of parts built about the origin (about X, then Y, then Z) and move it to loc."""
    M = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


def since(k):
    return made[k:]


def cut(o, c):
    """Cut the object c out of o (c leaves the model; the cut's faces take c's material); the result is applied."""
    if c in made:
        made.remove(c)
    md = o.modifiers.new("cut", "BOOLEAN")
    md.operation, md.object, md.solver = "DIFFERENCE", c, "EXACT"
    md.material_mode = "TRANSFER"
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    bpy.data.objects.remove(c)
    return o


def cutbox(o, lo, hi, m=None):
    c = cube(lo, hi, m)
    return cut(o, c)


def castor(r, w, top, wheel, fork):
    """A swivel castor at the origin rolling along X: tyre, hub, fork cheeks, swivel plate, a stem up to z = top."""
    k = len(made)
    cyl(r, (0, -w / 2, r), (0, w / 2, r), wheel, 20, min(0.004, w / 5))
    cyl(r * 0.45, (0, -w / 2 - 0.003, r), (0, w / 2 + 0.003, r), fork, 12)
    for s in (-1, 1):
        y0, y1 = sorted((s * (w / 2 + 0.004), s * (w / 2 + 0.008)))
        cube((-r * 0.35, y0, r * 0.85), (r * 0.35, y1, 2 * r + 0.012), fork, 0.0015)
    cube((-r * 0.5, -w / 2 - 0.008, 2 * r + 0.008), (r * 0.5, w / 2 + 0.008, 2 * r + 0.018), fork, 0.002)
    if top > 2 * r + 0.02:
        cyl(0.008, (0, 0, 2 * r + 0.018), (0, 0, top), fork, 12)
    return since(k)


def star(R, legw, z0, z1, hub_r, hub_z1, cr, cw, leg, wheel, fork, n=5, rot=9.0, drop=0.008):
    """A five-castor base about the origin, legs turned 9 degrees off the axes so its box is square."""
    for k in range(n):
        t = radians(rot + 360 * k / n)
        o = cube((0, -legw / 2, z0), (R + legw * 0.45, legw / 2, z1), leg, 0.003)
        for v in o.data.vertices:
            if v.co.x > R * 0.5:
                v.co.y *= 0.75
                if v.co.z > z0 + 1e-4:
                    v.co.z -= drop
        o.rotation_euler.z = t
        place(castor(cr, cw, z0, wheel, fork), (R * cos(t), R * sin(t), 0), t)
    cyl(hub_r, (0, 0, z0 - 0.004), (0, 0, hub_z1), leg, 24, 0.004)


def bake():
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def save(name, W, D, H):
    """Seat the model in its box (centred on x, back at y = 0, bottom at z = 0), export, print its size and triangles;
    flag it if it misses W x D x H by more than 4 mm."""
    bake()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = [o.matrix_world @ Vector(c) for o in made for c in o.evaluated_get(dg).bound_box]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    off = Vector((-(mn[0] + mx[0]) / 2, -mx[1], -mn[2]))
    for o in made:
        o.location += off
    bake()
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    me = bpy.context.view_layer.objects.active.data
    vs = [v.co for v in me.vertices]
    size = [max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)]
    bad = [f"{'WDH'[i]} {size[i]:.3f} wants {t:.3f}" for i, t in enumerate((W, D, H)) if abs(size[i] - t) > 0.004]
    print("WORKPLACE %s  %.3f x %.3f x %.3f  tris %d  slots %s %s" % (
        name, *size, sum(len(p.vertices) - 2 for p in me.polygons), [m.name for m in me.materials],
        ("OFF: " + "; ".join(bad)) if bad else "ok"))


# ---- shared looks ------------------------------------------------------------------------------------------------
def steel(name="Frame", rgb=(0.74, 0.75, 0.77), rough=0.3):
    return mat(name, lin(*rgb), rough, 0.3)   # mostly dielectric: fully metallic reads black at night


def rubber():
    return mat("Rubber", lin(0.09, 0.09, 0.095), 0.7)


def box(c, s, m, bevel=0.0):
    """A box by its bottom centre c = (x, y, z) and size s = (w, d, h)."""
    return cube((c[0] - s[0] / 2, c[1] - s[1] / 2, c[2]), (c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2]), m, bevel)


def tape_box(c, s, carton, tape, seam, rz=0.0):
    """A taped shipping carton by its bottom centre: kraft board, the flaps' seam and the tape over it, down both ends."""
    k = len(made)
    w, d, h = s
    box((0, 0, 0), s, carton, 0.004)
    cube((-w / 2 + 0.01, -0.0012, h - 0.0004), (w / 2 - 0.01, 0.0012, h + 0.0004), seam)        # the flaps' seam
    cube((-w / 2 - 0.0008, -0.024, h - 0.0001), (w / 2 + 0.0008, 0.024, h + 0.0009), tape)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * w / 2, sx * (w / 2 + 0.0009)))
        cube((x0, -0.024, h - 0.06), (x1, 0.024, h), tape)
    place(since(k), c, rz)


# ---- the models --------------------------------------------------------------------------------------------------
def med_lockers():
    """Ambulance overhead locker run: a white carcass in three bays, each with a lift-up clear polycarbonate door in
    an aluminium edge, a paddle latch, and a shelf of supplies behind it (glove boxes, dressing packs, a trauma bag)."""
    BODY, LATCH = mat("Body", lin(0.9, 0.91, 0.92), 0.4), steel("Latch", (0.72, 0.73, 0.75), 0.3)
    GLASS = mat("Glass", lin(0.82, 0.88, 0.92), 0.06, alpha=0.22)
    PACK, GLOVE, KIT, RUB = mat("Pack", lin(0.95, 0.95, 0.93), 0.7), mat("Glove", lin(0.33, 0.5, 0.86), 0.5), \
        mat("Kit", lin(0.93, 0.44, 0.1), 0.6), rubber()
    X, H, t, yc = 1.03, 0.62, 0.016, -0.272          # half width, height, board, the carcass front
    cube((-X, -0.012, 0), (X, 0, H), BODY, 0.002)                                   # back
    cube((-X, yc, H - t), (X, -0.012, H), BODY)                                     # top, bottom, ends
    cube((-X, yc, 0), (X, -0.012, t), BODY)
    for x0 in (-X, X - t):
        cube((x0, yc, t), (x0 + t, -0.012, H - t), BODY)
    xs = (-X, -X / 3, X / 3, X)
    for xd in xs[1:3]:
        cube((xd - 0.009, yc, t), (xd + 0.009, -0.012, H - t), BODY)
    yf = -0.288                                       # the face frame
    cube((-X, yf, H - 0.035), (X, yc, H), BODY, 0.003)
    cube((-X, yf, 0), (X, yc, 0.035), BODY, 0.003)
    for x0, x1 in ((-X, -X + 0.03), (X - 0.03, X)) + tuple((xd - 0.02, xd + 0.02) for xd in xs[1:3]):
        cube((x0, yf, 0.035), (x1, yc, H - 0.035), BODY, 0.002)
    for i in range(3):
        xl, xr = xs[i] + (0.03 if i == 0 else 0.02), xs[i + 1] - (0.03 if i == 2 else 0.02)
        cube((xl, -0.262, 0.30), (xr, -0.012, 0.314), BODY, 0.002)                   # the shelf
        a, b, zb, zt = xl - 0.012, xr + 0.012, 0.023, H - 0.023                     # the door, over its opening
        cube((a, -0.297, zt - 0.022), (b, -0.289, zt), BODY, 0.002)                 # hinge extrusion
        cyl(0.0035, (a + 0.01, -0.2895, zt + 0.001), (b - 0.01, -0.2895, zt + 0.001), LATCH, 10)   # piano hinge
        cube((a, -0.297, zb), (b, -0.289, zb + 0.032), BODY, 0.002)                 # grip extrusion
        for x0 in (a, b - 0.01):
            cube((x0, -0.296, zb + 0.032), (x0 + 0.01, -0.29, zt - 0.022), BODY, 0.0015)
        cube((a + 0.01, -0.2945, zb + 0.032), (b - 0.01, -0.2905, zt - 0.022), GLASS)
        xm = (a + b) / 2                                                             # paddle latch
        cube((xm - 0.045, -0.2995, zb + 0.006), (xm + 0.045, -0.297, zb + 0.027), LATCH, 0.0015)
        cube((xm - 0.032, -0.30, zb + 0.01), (xm + 0.032, -0.2994, zb + 0.016), RUB)
        # the supplies, different in each bay
        w = xr - xl
        if i == 0:
            for k in range(2):
                for j in range(3):
                    box((xl + 0.08 + k * 0.135, -0.14, t + 0.063 * j), (0.125, 0.235, 0.062), GLOVE, 0.003)
            for k in range(4):
                cyl(0.035, (xl + 0.33 + k * 0.073, -0.24, t + 0.035), (xl + 0.33 + k * 0.073, -0.17, t + 0.035), PACK, 16, 0.004)
            for k in range(3):
                box((xl + 0.36 + k * 0.105, -0.11, t), (0.1, 0.16, 0.05 + 0.02 * (k % 2)), PACK, 0.004)
            box((xl + 0.15, -0.13, 0.314), (0.26, 0.2, 0.16), KIT, 0.02)
            for j in range(4):
                box((xl + 0.42, -0.14, 0.314 + 0.045 * j), (0.22, 0.2, 0.044), PACK, 0.004)
            box((xl + 0.58, -0.15, 0.314), (0.09, 0.15, 0.12), GLOVE, 0.003)
        elif i == 1:
            box((xl + 0.21, -0.135, t), (0.36, 0.22, 0.24), KIT, 0.03)                 # the trauma bag
            cube((xl + 0.04, -0.247, t + 0.17), (xl + 0.38, -0.244, t + 0.19), RUB)     # its zip
            box((xl + 0.21, -0.135, t + 0.24), (0.06, 0.03, 0.014), RUB, 0.004)         # its handle
            for k in range(3):
                box((xl + 0.47 + k * 0.065, -0.15, t), (0.058, 0.2, 0.12 + 0.03 * k), PACK, 0.004)
            for k in range(4):
                box((xl + 0.075 + k * 0.13, -0.135, 0.314), (0.125, 0.235, 0.24 - 0.0 * k), GLOVE, 0.003)
            box((xl + w - 0.06, -0.14, 0.314), (0.09, 0.2, 0.08), PACK, 0.004)
        else:
            for k in range(5):
                cyl(0.04, (xl + 0.07 + k * 0.085, -0.2, t), (xl + 0.07 + k * 0.085, -0.2, t + 0.19), PACK, 18, 0.006)
                cyl(0.014, (xl + 0.07 + k * 0.085, -0.2, t + 0.19), (xl + 0.07 + k * 0.085, -0.2, t + 0.215), KIT, 12)
            for k in range(2):
                box((xl + 0.47 + k * 0.1, -0.09, t), (0.095, 0.13, 0.09), PACK, 0.004)
            box((xl + 0.15, -0.135, 0.314), (0.28, 0.23, 0.062), GLOVE, 0.003)
            box((xl + 0.15, -0.135, 0.376), (0.28, 0.23, 0.062), GLOVE, 0.003)
            for k in range(5):
                cyl(0.03, (xl + 0.34 + k * 0.064, -0.235, 0.344), (xl + 0.34 + k * 0.064, -0.17, 0.344), PACK, 16, 0.004)
            box((xl + 0.5, -0.1, 0.314), (0.2, 0.15, 0.11), KIT, 0.015)
    save("lsw_med_lockers", 2.06, 0.30, 0.62)


def drawer_bank():
    """Ambulance drawer bank: a white carcass with five overlay drawers in shadow gaps, each with a recessed
    aluminium cup pull and a label in a clip-on holder."""
    BODY, HANDLE, LABEL = mat("Body", lin(0.9, 0.9, 0.9), 0.4), steel("Handle", (0.7, 0.71, 0.73), 0.35), \
        mat("Label", lin(0.97, 0.96, 0.9), 0.7)
    yc = -0.281
    cube((-0.30, yc, 0), (0.30, 0, 0.80), BODY, 0.003)
    hs = [0.13, 0.13, 0.15, 0.17, 0.21]
    g = 0.0025
    hs = [h * (0.794 - 4 * g) / sum(hs) for h in hs]
    z1 = 0.797
    for h in hs:
        z0 = z1 - h
        o = cube((-0.2985, -0.297, z0), (0.2985, yc, z1), BODY)
        cutbox(o, (-0.075, -0.31, z1 - 0.048), (0.075, -0.287, z1 - 0.018), HANDLE)    # the recessed pull
        bev(o, 0.0025)
        zl = z1 - 0.07                                                                 # the label in its holder
        cube((-0.055, -0.2992, zl - 0.03), (0.055, -0.297, zl), HANDLE, 0.0008)
        cube((-0.05, -0.30, zl - 0.026), (0.05, -0.2991, zl - 0.004), LABEL)
        z1 = z0 - g
    save("lsw_drawer_bank", 0.60, 0.30, 0.80)


def oxygen():
    """Two medical oxygen cylinders (black, white shoulders) in a wall bracket: back plate, base tray with cups, two
    webbing straps with buckles, pin-index valves with regulators, gauges and flow knobs."""
    CYL, SHO = mat("Cylinder", lin(0.07, 0.07, 0.075), 0.35), mat("Shoulder", lin(0.93, 0.93, 0.92), 0.35)
    BR, BRASS = steel("Bracket", (0.62, 0.64, 0.66), 0.4), mat("Brass", lin(0.78, 0.6, 0.3), 0.35, 0.35)
    RUB, DIAL = rubber(), mat("Dial", lin(0.95, 0.95, 0.93), 0.4)
    yc, r = -0.115, 0.07
    cube((-0.19, -0.012, 0.06), (0.19, 0, 0.74), BR, 0.004)                         # back plate
    zprism(rrect(-0.20, 0.20, -0.20, -0.005, 0.03), 0.0, 0.006, BR, 0.002)          # base tray
    for x in (-0.095, 0.095):
        lathe([(0, 0.008), (0.045, 0.009), (0.063, 0.016), (r, 0.04), (r, 0.70)], CYL, (x, yc, 0), 32)
        lathe([(r, 0.70), (0.068, 0.73), (0.06, 0.758), (0.045, 0.782), (0.027, 0.798), (0.018, 0.803), (0, 0.804)],
              SHO, (x, yc, 0), 32)
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.006, minor_radius=0.005, major_segments=32, minor_segments=8,
                                         location=(x, yc, 0.035))
        active(BR)                                                                   # the tray's cup
        lathe([(r + 0.0006, 0.43), (r + 0.0006, 0.55)], DIAL, (x, yc, 0), 32, arc=(radians(-150), radians(-30)))  # label
        for z in (0.28, 0.6):                                                        # strap, buckle, its stand-off
            lathe([(r + 0.0015, z), (r + 0.0015, z + 0.035)], RUB, (x, yc, 0), 32, solidify=0.002)
            cube((x - 0.016, yc - r - 0.008, z - 0.004), (x + 0.016, yc - r - 0.002, z + 0.039), BR, 0.002)
            cube((x - 0.015, -0.05, z - 0.01), (x + 0.015, -0.012, z + 0.045), BR, 0.003)
        cyl(0.017, (x, yc, 0.80), (x, yc, 0.83), BRASS, 16, 0.002)                   # neck
        cube((x - 0.022, yc - 0.022, 0.83), (x + 0.022, yc + 0.022, 0.895), BRASS, 0.004)   # valve body
        cyl(0.006, (x, yc + 0.022, 0.86), (x, yc + 0.05, 0.86), BRASS, 12)
        cyl(0.004, (x, yc, 0.895), (x, yc, 0.93), BRASS, 12)                          # spindle and its handwheel
        cyl(0.022, (x, yc, 0.93), (x, yc, 0.94), RUB, 20, 0.002)
        cube((x - 0.03, yc - 0.06, 0.845), (x + 0.03, yc - 0.022, 0.885), BRASS, 0.004)   # the regulator's yoke
        cyl(0.012, (x, yc - 0.05, 0.885), (x, yc - 0.05, 0.92), BRASS, 16)
        gz = 0.966                                                                    # gauge, facing out
        cyl(0.032, (x, yc - 0.03, gz), (x, yc - 0.065, gz), BRASS, 24, 0.003)
        cyl(0.027, (x, yc - 0.065, gz), (x, yc - 0.066, gz), DIAL, 24)
        cube((x - 0.0012, yc - 0.0668, gz - 0.002), (x + 0.018, yc - 0.0664, gz + 0.0004), RUB)
        cyl(0.034, (x, yc - 0.03, gz), (x, yc - 0.032, gz), BRASS, 24)
        cyl(0.013, (x + 0.03, yc - 0.045, 0.865), (x + 0.055, yc - 0.045, 0.865), RUB, 16, 0.002)   # flow knob
        cyl(0.004, (x - 0.03, yc - 0.045, 0.865), (x - 0.05, yc - 0.045, 0.86), BRASS, 10)          # outlet barb
    save("lsw_oxygen", 0.40, 0.20, 1.00)


def squad_bench():
    """Ambulance squad bench: an aluminium storage base with its kick plate and lid latches, three vinyl seat
    cushions and back pads, a lap belt buckled across each seat."""
    VINYL, FRAME, BELT, RUB = mat("Vinyl", lin(0.16, 0.2, 0.27), 0.45), steel("Frame", (0.76, 0.77, 0.79), 0.35), \
        mat("Belt", lin(0.1, 0.1, 0.11), 0.8), rubber()
    cube((-0.75, -0.39, 0.0), (0.75, -0.012, 0.40), FRAME, 0.004)                    # the base box
    cube((-0.75, -0.012, 0.0), (0.75, 0.0, 0.85), FRAME, 0.002)                      # the wall lining behind
    cube((-0.745, -0.396, 0.0), (0.745, -0.388, 0.11), FRAME, 0.003)                 # kick plate
    for i in range(12):                                                              # its tread pattern
        cube((-0.72 + i * 0.125, -0.398, 0.03), (-0.70 + i * 0.125, -0.395, 0.08), FRAME, 0.001)
    cube((-0.75, -0.40, 0.355), (0.75, -0.385, 0.40), FRAME, 0.003)                  # the lid's front edge
    for x in (-0.5, 0.0, 0.5):                                                       # lid latches
        cube((x - 0.04, -0.403, 0.30), (x + 0.04, -0.396, 0.345), FRAME, 0.002)
        cube((x - 0.025, -0.405, 0.31), (x + 0.025, -0.402, 0.322), RUB)
    for i in range(3):
        c = -0.5 + 0.5 * i
        cube((c - 0.2475, -0.45, 0.40), (c + 0.2475, -0.02, 0.48), VINYL, 0.025)      # seat cushion
        cube((c - 0.2475, -0.075, 0.50), (c + 0.2475, -0.012, 0.85), VINYL, 0.025)    # back pad
        for s in (-1, 1):                                                           # lap belt halves to the buckle
            A, M = Vector((c + s * 0.21, -0.03)), Vector((c, -0.27))
            u = (M - A).normalized()
            nrm = Vector((-u.y, u.x)) * 0.048
            end = M - u * (0.07 if s < 0 else 0.0)
            pts = [(A.x, A.y, 0.405), ((A + u * 0.025).x, (A + u * 0.025).y, 0.478), ((A + u * 0.06).x, (A + u * 0.06).y, 0.4825),
                   (end.x, end.y, 0.4825)]
            ribbon([(p[0] - nrm.x / 2, p[1] - nrm.y / 2, p[2]) for p in pts], (nrm.x, nrm.y, 0), BELT, 0.002)
            cube((A.x - 0.02, -0.03, 0.38), (A.x + 0.02, -0.02, 0.41), FRAME, 0.002)  # its anchor
            if s < 0:
                k = len(made)
                box((0, 0, 0), (0.075, 0.05, 0.014), FRAME, 0.004)                    # the buckle
                box((0.005, 0, 0.014), (0.03, 0.03, 0.002), RUB, 0.001)
                place(since(k), ((end + M) / 2).to_3d() + Vector((0, 0, 0.481)), atan2(u.y, u.x))
    save("lsw_squad_bench", 1.50, 0.45, 0.85)


def defib():
    """A defibrillator-monitor in the LIFEPAK manner: charcoal case with black side pouches, carry handle with its
    grip, the screen in a black bezel, keys, energy/charge/shock buttons, a speed dial, and two coiled cables."""
    BODY, SCREEN, CABLE, RUB = mat("Body", lin(0.3, 0.31, 0.33), 0.5), mat("Screen", lin(0.03, 0.05, 0.06), 0.15), \
        mat("Cable", lin(0.62, 0.64, 0.66), 0.5), rubber()
    SHOCK, CHARGE = mat("Shock", lin(0.95, 0.42, 0.08), 0.4), mat("Charge", lin(0.95, 0.8, 0.15), 0.4)
    cube((-0.17, -0.21, 0.0), (0.17, 0.0, 0.255), BODY, 0.018)                      # case
    cube((-0.165, -0.214, 0.012), (0.165, -0.2, 0.245), BODY, 0.006)                  # front moulding
    for s in (-1, 1):                                                                 # side pouches
        x0, x1 = sorted((s * 0.168, s * 0.2))
        cube((x0, -0.19, 0.03), (x1, -0.02, 0.215), RUB, 0.012)
        cube((x0 + (0.004 if s < 0 else -0.004), -0.192, 0.20), (x1, -0.018, 0.207), RUB, 0.002)   # zip flap
    pipe([(-0.14, -0.105, 0.24), (-0.14, -0.105, 0.333), (0.14, -0.105, 0.333), (0.14, -0.105, 0.24)], 0.013, BODY, 0.03, sides=16)
    cyl(0.017, (-0.09, -0.105, 0.333), (0.09, -0.105, 0.333), RUB, 20, 0.004)        # handle grip
    cube((-0.155, -0.2165, 0.10), (0.045, -0.212, 0.238), RUB, 0.003)                 # bezel and screen
    screen_front(-0.147, 0.037, 0.108, 0.230, -0.2168, SCREEN)
    for i in range(5):                                                                # soft keys under it
        cube((-0.15 + i * 0.04, -0.217, 0.07), (-0.122 + i * 0.04, -0.213, 0.088), RUB, 0.002)
    cyl(0.011, (-0.135, -0.213, 0.035), (-0.135, -0.219, 0.035), mat("On", lin(0.2, 0.7, 0.3), 0.4), 16)
    for z, m in ((0.215, RUB), (0.16, CHARGE), (0.095, SHOCK)):                       # energy, charge, shock
        cyl(0.019, (0.105, -0.213, z), (0.105, -0.22, z), m, 24, 0.003)
        cyl(0.025, (0.105, -0.212, z), (0.105, -0.215, z), RUB, 24, 0.002)
    cyl(0.017, (0.072, -0.213, 0.04), (0.072, -0.222, 0.04), RUB, 24, 0.003)          # speed dial
    for k in range(3):                                                                # cable sockets low right
        cube((0.115 + k * 0.016, -0.216, 0.028), (0.127 + k * 0.016, -0.212, 0.05), RUB, 0.002)
    pts = helix((0.0, -0.06, 0.0), 0.04, 0.265, 0.285, 2.2, n=16)                     # the ECG cable coiled on top
    pts = [(p[0] * 1.3, p[1], p[2]) for p in pts]
    pipe([(0.0, -0.035, 0.26)] + [(p[0] + 0.0, p[1], p[2]) for p in pts] + [(0.07, -0.03, 0.29), (0.13, -0.03, 0.27)],
         0.0035, CABLE, sides=8)
    cube((0.13, -0.04, 0.255), (0.16, -0.02, 0.272), CABLE, 0.003)                    # its trunk connector
    coil = helix((0.183, -0.235, 0.0), 0.0105, 0.205, 0.05, 11, n=10)                 # coiled lead down the corner
    pipe([(0.125, -0.216, 0.045), (0.15, -0.23, 0.05), (0.183, -0.235, 0.05)] + coil[::-1][1:] +
         [(0.183, -0.235, 0.215), (0.183, -0.17, 0.23), (0.2, -0.13, 0.21)], 0.0028, CABLE, 0.01, sides=8)
    save("lsw_defib", 0.40, 0.25, 0.35)


def crash_cart():
    """Red crash cart: steel body on four castors with a bumper, five drawers with full-width pulls, a breakaway
    lock bar with its numbered seal, a grey moulded top with a raised lip and a tube rail, push handle and side rail."""
    BODY, TOP, HANDLE, RUB = mat("Body", lin(0.72, 0.07, 0.06), 0.4), mat("Top", lin(0.56, 0.57, 0.59), 0.45), \
        steel("Handle", (0.75, 0.76, 0.78), 0.3), rubber()
    SEAL, LABEL = mat("Seal", lin(0.98, 0.8, 0.1), 0.4), mat("Label", lin(0.95, 0.95, 0.93), 0.6)
    for x in (-0.205, 0.205):
        for y in (-0.08, -0.37):
            place(castor(0.05, 0.03, 0.125, RUB, HANDLE), (x, y, 0), radians(90))
    cube((-0.255, -0.43, 0.125), (0.255, -0.02, 0.875), BODY, 0.006)                  # body
    pipe([(x, y, 0.15) for x, y in rrect(-0.262, 0.262, -0.437, -0.013, 0.02)], 0.012, RUB, closed=True, sides=10)
    g, zb, zt = 0.003, 0.14, 0.865
    hs = [3, 3, 3, 6, 9]
    hs = [h * (zt - zb - 4 * g) / sum(hs) for h in hs]
    z1 = zt
    for h in hs:
        cube((-0.25, -0.44, z1 - h), (0.25, -0.43, z1), BODY, 0.003)                   # drawer front
        cube((-0.19, -0.4495, z1 - 0.032), (0.19, -0.4425, z1 - 0.019), HANDLE, 0.003)  # full-width pull
        for x in (-0.185, 0.185):
            cube((x - 0.008, -0.443, z1 - 0.032), (x + 0.008, -0.44, z1 - 0.019), HANDLE, 0.001)
        cube((-0.23, -0.4415, z1 - h + 0.012), (-0.17, -0.44, z1 - h + 0.032), LABEL)
        z1 -= h + g
    cube((0.212, -0.4495, 0.16), (0.238, -0.4415, 0.85), HANDLE, 0.003)                # breakaway lock bar
    cube((0.205, -0.4505, 0.80), (0.245, -0.444, 0.84), HANDLE, 0.002)                 # its hasp and the seal
    pipe([(0.225, -0.4505, 0.82), (0.225, -0.4495, 0.80), (0.222, -0.4495, 0.77)], 0.0016, SEAL, 0.005, sides=6)
    cube((0.212, -0.45, 0.735), (0.232, -0.4465, 0.775), SEAL, 0.002)
    # the moulded top, its raised lip, the tube rail on three sides
    zprism(rrect(-0.272, 0.272, -0.447, -0.008, 0.03), 0.875, 0.905, TOP, 0.008)
    lip = rrect(-0.268, 0.268, -0.443, -0.012, 0.026)
    ribbon([(x, y, 0.905) for x, y in lip], (0, 0, 0.022), TOP, 0.008, closed=True)
    for x in (-0.24, 0.24):
        for y in (-0.03, -0.40):
            cyl(0.008, (x, y, 0.92), (x, y, 0.94), HANDLE, 12)
    pipe([(-0.24, -0.40, 0.942), (-0.24, -0.03, 0.942), (0.24, -0.03, 0.942), (0.24, -0.40, 0.942)], 0.008, HANDLE, 0.03, sides=12)
    pipe([(-0.255, -0.08, 0.82), (-0.29, -0.08, 0.84), (-0.29, -0.37, 0.84), (-0.255, -0.37, 0.82)], 0.0115, HANDLE, 0.03, sides=14)
    for y in (-0.08, -0.37):                                                           # the side accessory rail
        cube((0.255, y - 0.012, 0.60), (0.29, y + 0.012, 0.625), HANDLE, 0.002)
    cyl(0.0085, (0.2915, -0.06, 0.6125), (0.2915, -0.39, 0.6125), HANDLE, 14)
    save("lsw_crash_cart", 0.60, 0.45, 0.95)


def supply_cabinet():
    """Clinical supply cabinet: grey steel carcass on a plinth, two solid doors below, two aluminium-framed glass
    doors above showing four shelves of coloured picking bins and boxed supplies; bar handles and a lock."""
    BODY, GLASS, BIN = mat("Body", lin(0.86, 0.87, 0.87), 0.45), mat("Glass", lin(0.85, 0.9, 0.92), 0.05, alpha=0.18), \
        mat("Bin", lin(0.18, 0.4, 0.78), 0.45)
    HANDLE, BOX, RUB = steel("Handle", (0.75, 0.76, 0.78), 0.3), mat("Box", lin(0.95, 0.95, 0.93), 0.7), rubber()
    yc = -0.355
    for x0 in (-0.6, 0.58):
        cube((x0, yc, 0), (x0 + 0.02, 0, 2.0), BODY, 0.003)                           # ends
    cube((-0.6, yc, 1.98), (0.6, 0, 2.0), BODY, 0.003)                                # top
    cube((-0.58, -0.33, 0), (0.58, 0, 0.08), RUB, 0.002)                              # plinth
    cube((-0.58, yc, 0.08), (0.58, 0, 0.10), BODY)                                    # bottom
    cube((-0.58, -0.015, 0.10), (0.58, 0, 1.98), BODY)                                # back
    cube((-0.58, yc, 0.85), (0.58, -0.015, 0.87), BODY)                               # the fixed mid shelf
    for x0, x1 in ((-0.598, -0.0015), (0.0015, 0.598)):
        cube((x0, -0.372, 0.10), (x1, yc, 0.848), BODY, 0.003)                        # solid lower doors
        a, b = x0, x1                                                                 # glass upper doors
        for lo, hi in (((a, -0.372, 0.872), (b, yc, 0.912)), ((a, -0.372, 1.938), (b, yc, 1.978)),
                       ((a, -0.372, 0.912), (a + 0.04, yc, 1.938)), ((b - 0.04, -0.372, 0.912), (b, yc, 1.938))):
            cube(lo, hi, BODY, 0.003)
        cube((a + 0.04, -0.366, 0.912), (b - 0.04, -0.363, 1.938), GLASS)
        hx = x1 - 0.035 if x0 < 0 else x0 + 0.035                                     # handles at the meeting stiles
        for z0, z1 in ((0.60, 0.80), (0.95, 1.15)):
            pipe([(hx, -0.372, z0), (hx, -0.394, z0 + 0.015), (hx, -0.394, z1 - 0.015), (hx, -0.372, z1)], 0.006, HANDLE, 0.012, sides=10)
    cyl(0.009, (-0.035, -0.372, 0.78), (-0.035, -0.377, 0.78), HANDLE, 16)            # lock
    for z in (1.15, 1.43, 1.71):                                                      # shelves
        cube((-0.58, -0.34, z - 0.02), (0.58, -0.015, z), BODY, 0.002)
        cube((-0.58, -0.342, z - 0.035), (0.58, -0.33, z), BODY, 0.002)

    def bin_(x, z, w, h, d=0.30):
        prof = [(-0.02, 0), (-0.02 - d, 0), (-0.02 - d, h * 0.55), (-0.02 - d + 0.025, h * 0.6),
                (-0.02 - d * 0.7, h), (-0.02, h)]
        xprism([(y, z + q) for y, q in prof], x - w / 2 + 0.003, x + w / 2 - 0.003, BIN, 0.003)
        cube((x - w * 0.3, -0.02 - d - 0.0015, z + h * 0.16), (x + w * 0.3, -0.02 - d + 0.001, z + h * 0.42), BOX)  # label

    for k in range(5):                                                                # big bins, supplies poking up
        bin_(-0.464 + k * 0.232, 0.87, 0.232, 0.16)
        for j in range(2):
            box((-0.464 + k * 0.232 + (j - 0.5) * 0.1, -0.12 - 0.05 * j, 0.87 + 0.13), (0.08, 0.1, 0.06 + 0.02 * ((k + j) % 3)), BOX, 0.003)
    for k in range(6):
        bin_(-0.483 + k * 0.193, 1.15, 0.193, 0.13, 0.28)
        box((-0.483 + k * 0.193, -0.13, 1.15 + 0.1), (0.12, 0.12, 0.05 + 0.015 * (k % 3)), BOX, 0.003)
    x = -0.565                                                                        # boxed dressings
    for k, (w, h) in enumerate(((0.2, 0.2), (0.2, 0.2), (0.16, 0.14), (0.22, 0.22), (0.16, 0.14), (0.18, 0.2))):
        box((x + w / 2, -0.18, 1.43), (w, 0.28, h), BOX if k % 3 else BIN, 0.004)
        x += w + 0.008
    for k in range(4):
        bin_(-0.435 + k * 0.29, 1.71, 0.29, 0.18)
        box((-0.435 + k * 0.29, -0.14, 1.71 + 0.15), (0.16, 0.12, 0.06), BOX, 0.003)
    save("lsw_supply_cabinet", 1.20, 0.40, 2.00)


def ventilator():
    """ICU ventilator on its five-castor stand: pole and mount, the ventilation unit with its ports and press-and-turn
    knob, the tilted touch screen above, a hinged support arm holding the corrugated breathing circuit, a Y-piece."""
    BODY, SCREEN = mat("Body", lin(0.9, 0.91, 0.9), 0.4), mat("Screen", lin(0.03, 0.05, 0.06), 0.15)
    HOSE, FRAME, RUB = mat("Hose", lin(0.55, 0.75, 0.92), 0.3, alpha=0.8), steel(), rubber()
    star(0.229, 0.04, 0.075, 0.10, 0.05, 0.13, 0.03, 0.022, FRAME, RUB, FRAME, rot=3)
    cyl(0.022, (0, 0, 0.12), (0, 0, 0.80), FRAME, 20)                                 # pole
    cyl(0.03, (0, 0, 0.42), (0, 0, 0.46), FRAME, 20, 0.003)
    cube((-0.12, -0.08, 0.78), (0.12, 0.08, 0.80), FRAME, 0.003)                     # mount plate
    cube((-0.19, -0.16, 0.80), (0.19, 0.12, 1.00), BODY, 0.02)                        # the ventilation unit
    cube((-0.17, -0.163, 0.82), (0.17, -0.155, 0.98), BODY, 0.006)                    # its front panel
    for x, rr in ((-0.075, 0.04), (0.06, 0.028)):                                    # expiratory valve, inspiratory port
        cyl(rr, (x, -0.16, 0.88), (x, -0.18, 0.88), BODY, 24, 0.004)
        cyl(0.012, (x, -0.18, 0.88), (x, -0.205, 0.88), RUB, 16, 0.002)
    cyl(0.022, (0.14, -0.16, 0.93), (0.14, -0.185, 0.93), RUB, 24, 0.004)              # press-and-turn knob
    cyl(0.026, (0.14, -0.158, 0.93), (0.14, -0.165, 0.93), BODY, 24, 0.002)
    for i in range(6):                                                                 # side vents
        cube((0.1895, -0.10 + i * 0.03, 0.84), (0.1905, -0.088 + i * 0.03, 0.95), RUB)
    k = len(made)                                                                      # the screen, tilted back
    cube((-0.20, -0.035, 0.0), (0.20, 0.035, 0.295), BODY, 0.015)
    cube((-0.192, -0.039, 0.012), (0.192, -0.034, 0.283), RUB, 0.004)
    screen_front(-0.17, 0.17, 0.035, 0.27, -0.0395, SCREEN)
    cube((-0.06, -0.02, 0.295), (0.06, 0.02, 0.302), mat("Alarm", lin(0.3, 0.5, 0.95), 0.4, 0, 1.0), 0.002)  # alarm light bar
    place(since(k), (0, -0.11, 1.0), rx=radians(-12))
    pipe([(-0.19, 0.02, 0.92), (-0.215, 0.02, 0.92), (-0.215, 0.02, 1.18), (-0.215, -0.19, 1.18)], 0.009, FRAME, 0.04)  # arm
    ball(0.016, (-0.215, 0.02, 1.15), FRAME)
    cube((-0.23, -0.215, 1.155), (-0.20, -0.185, 1.19), BODY, 0.004)                   # its hose clip
    a = [(0.06, -0.205, 0.88), (0.06, -0.23, 0.86), (0.03, -0.235, 0.70), (-0.10, -0.235, 0.66), (-0.19, -0.228, 0.78),
         (-0.215, -0.22, 1.10), (-0.212, -0.215, 1.20), (-0.19, -0.222, 1.13), (-0.17, -0.228, 1.04)]
    b = [(-0.075, -0.205, 0.88), (-0.075, -0.225, 0.85), (-0.085, -0.232, 0.76), (-0.16, -0.236, 0.73), (-0.225, -0.225, 0.86),
         (-0.228, -0.205, 1.10), (-0.218, -0.19, 1.205), (-0.19, -0.205, 1.13), (-0.17, -0.212, 1.04)]
    for pts in (a, b):
        pts = [(x, y - 0.002 if y < -0.215 else y, z) for x, y, z in pts]       # out to the stand's box
        sweep(pts, 0.011, HOSE, 8, 0.003, 0.12, 0.012, 0.05)
    cube((-0.185, -0.235, 1.0), (-0.155, -0.205, 1.045), BODY, 0.006)                  # Y-piece and its elbow
    cyl(0.009, (-0.17, -0.22, 1.0), (-0.17, -0.22, 0.96), BODY, 16, 0.002)
    save("lsw_ventilator", 0.50, 0.50, 1.30)


def bed_pendant():
    """Bedhead services trunking: an aluminium extrusion with a projecting canopy, its lit diffuser underneath; medical
    gas outlets (oxygen, air, vacuum), switched 13 A sockets, the nurse-call point and the reading-light switch."""
    BODY, OUTLET, LIGHT = mat("Body", lin(0.92, 0.92, 0.9), 0.4), mat("Outlet", lin(0.97, 0.97, 0.96), 0.35), \
        mat("Light", lin(1.0, 0.95, 0.85), 0.4, 0, 2.0)
    RUB, VAC, CALL, CHROME = rubber(), mat("Vacuum", lin(0.95, 0.78, 0.1), 0.4), mat("Call", lin(0.82, 0.1, 0.08), 0.4), \
        steel("Chrome", (0.8, 0.81, 0.83), 0.25)
    P = [(0, 0), (-0.098, 0), (-0.108, 0.006), (-0.11, 0.016), (-0.11, 0.30), (-0.24, 0.385), (-0.25, 0.395),
         (-0.25, 0.445), (-0.243, 0.455), (-0.19, 0.49), (-0.17, 0.50), (0, 0.50)]
    xprism(P, -1.0, 1.0, BODY, 0.003)
    A, B = Vector((-0.11, 0.30)), Vector((-0.24, 0.385))
    d = (B - A).normalized()
    n = Vector((d.y, -d.x)) if d.y < 0 else Vector((-d.y, d.x))
    n = n if n.y < 0 else -n                                                           # out of the canopy's underside
    q = [A + (B - A) * t for t in (0.1, 0.92)]
    xprism([tuple(q[0] - n * 0.002), tuple(q[1] - n * 0.002), tuple(q[1] + n * 0.0015), tuple(q[0] + n * 0.0015)],
           -0.35, 0.35, LIGHT)                                                         # the reading light's diffuser
    yf, z = -0.11, 0.16
    for x in (-0.5, 0.5):                                                              # cover joints
        cube((x - 0.001, yf - 0.0006, 0.012), (x + 0.001, yf + 0.001, 0.298), RUB)
    cube((-0.995, yf - 0.0006, 0.055), (0.995, yf + 0.001, 0.057), RUB)
    for x, ring in ((-0.80, OUTLET), (-0.68, RUB), (-0.56, VAC), (-0.44, OUTLET)):     # gas outlets
        cube((x - 0.045, yf - 0.008, z - 0.055), (x + 0.045, yf, z + 0.055), OUTLET, 0.003)
        cyl(0.031, (x, yf - 0.008, z - 0.008), (x, yf - 0.013, z - 0.008), ring, 24, 0.0015)
        cyl(0.02, (x, yf - 0.013, z - 0.008), (x, yf - 0.032, z - 0.008), CHROME, 24, 0.002)
        cyl(0.008, (x, yf - 0.032, z - 0.008), (x, yf - 0.0325, z - 0.008), RUB, 12)
        cube((x - 0.03, yf - 0.0085, z + 0.033), (x + 0.03, yf - 0.008, z + 0.047), ring if ring is not OUTLET else CHROME)
    for x in (0.22, 0.42, 0.62):                                                       # twin switched sockets
        cube((x - 0.073, yf - 0.009, z - 0.043), (x + 0.073, yf, z + 0.043), OUTLET, 0.003)
        for xs in (x - 0.036, x + 0.036):
            cube((xs - 0.002, yf - 0.0095, z + 0.002), (xs + 0.002, yf - 0.009, z + 0.016), RUB)
            for dx in (-0.0115, 0.0115):
                cube((xs + dx - 0.004, yf - 0.0095, z - 0.016), (xs + dx + 0.004, yf - 0.009, z - 0.011), RUB)
            sx = xs + (0.024 if xs > x else -0.024)
            cube((sx - 0.005, yf - 0.012, z + 0.018), (sx + 0.005, yf - 0.009, z + 0.034), OUTLET, 0.001)
            cube((sx - 0.003, yf - 0.0122, z + 0.028), (sx + 0.003, yf - 0.012, z + 0.032), CALL)
    x = 0.84                                                                           # nurse call
    cube((x - 0.043, yf - 0.009, z - 0.043), (x + 0.043, yf, z + 0.043), OUTLET, 0.003)
    cyl(0.016, (x - 0.01, yf - 0.009, z + 0.008), (x - 0.01, yf - 0.016, z + 0.008), CALL, 24, 0.002)
    cyl(0.007, (x + 0.022, yf - 0.009, z + 0.008), (x + 0.022, yf - 0.013, z + 0.008), RUB, 16, 0.001)
    cyl(0.006, (x, yf - 0.009, z - 0.026), (x, yf - 0.0095, z - 0.026), RUB, 12)
    cube((-0.03, yf - 0.009, 0.215), (0.03, yf, 0.275), OUTLET, 0.002)                 # reading-light switch
    cube((-0.009, yf - 0.013, 0.232), (0.009, yf - 0.009, 0.258), OUTLET, 0.001)
    save("lsw_bed_pendant", 2.00, 0.25, 0.50)


def radio_charger():
    """A four-bay gang charger: a sloped base with a moulded cup per bay and a green LED in front of each, four
    handheld radios standing in it (speaker grille, display, knobs, stubby antenna, PTT, belt clip)."""
    BODY, RADIO = mat("Body", lin(0.2, 0.2, 0.21), 0.5), mat("Radio", lin(0.09, 0.09, 0.095), 0.45)
    LED, RUB = mat("Led", (0.1, 1.0, 0.25), 0.4, 0, 4.0), rubber()
    xprism([(0, 0), (-0.155, 0), (-0.16, 0.006), (-0.16, 0.034), (-0.152, 0.044), (-0.02, 0.07), (0, 0.07)],
           -0.30, 0.30, BODY, 0.004)
    for i in range(4):
        x = -0.21 + 0.14 * i
        cube((x - 0.048, -0.125, 0.03), (x + 0.048, -0.035, 0.105), BODY, 0.012)
        cube((x - 0.036, -0.104, 0.1048), (x + 0.036, -0.056, 0.1056), RUB)
        cube((x - 0.006, -0.141, 0.044), (x + 0.006, -0.136, 0.05), LED, 0.001)
        cube((x + 0.012, -0.141, 0.044), (x + 0.02, -0.136, 0.049), RUB, 0.001)
        k = len(made)
        cube((-0.029, -0.02, 0), (0.029, 0.02, 0.135), RADIO, 0.008)                  # body
        cube((-0.0295, -0.002, 0.0), (0.0295, 0.0225, 0.07), RADIO, 0.006)            # battery
        for j in range(6):
            cube((-0.02, -0.0205, 0.092 + j * 0.0065), (0.02, -0.0195, 0.0955 + j * 0.0065), RUB)
        cube((-0.019, -0.0206, 0.066), (0.019, -0.0195, 0.086), mat("Display", lin(0.12, 0.2, 0.16), 0.2, 0, 0.6)
             if i == 0 else bpy.data.materials["Display"])
        cyl(0.0075, (-0.013, 0.004, 0.13), (-0.013, 0.004, 0.18), RUB, 12, 0.002)      # antenna
        cyl(0.005, (-0.013, 0.004, 0.18), (-0.013, 0.004, 0.185), RUB, 12, 0.0015)
        cyl(0.0085, (0.012, 0.002, 0.13), (0.012, 0.002, 0.15), RUB, 16, 0.0015)       # knob
        cube((0.004, -0.006, 0.133), (0.01, 0.001, 0.142), mat("Alert", lin(0.95, 0.45, 0.08), 0.4) if i == 0
             else bpy.data.materials["Alert"], 0.001)                                   # emergency key
        cube((-0.0305, -0.012, 0.075), (-0.0285, 0.008, 0.108), RUB, 0.001)             # PTT
        cube((-0.012, 0.022, 0.06), (0.012, 0.026, 0.11), RUB, 0.002)                  # belt clip
        place(since(k), (x, -0.08, 0.065))
    save("lsw_radio_charger", 0.60, 0.16, 0.25)


def water_dispenser():
    """Bottled water dispenser: a white cabinet with a dark tap alcove, hot and cold push taps, a drip tray with its
    grille, indicator lights, a cupboard door below; an inverted, ribbed blue 18.9 l bottle on the collar on top."""
    BODY, BOTTLE, TAP = mat("Body", lin(0.93, 0.93, 0.92), 0.35), mat("Bottle", lin(0.35, 0.62, 0.9), 0.08, alpha=0.5), \
        mat("Tap", lin(0.82, 0.83, 0.84), 0.35)
    HOT, COLD, RUB = mat("Hot", lin(0.85, 0.12, 0.1), 0.35), mat("Cold", lin(0.12, 0.35, 0.85), 0.35), rubber()
    yc = -0.165
    o = cube((-0.16, -0.33, 0.012), (0.16, 0.0, 0.98), BODY)
    cutbox(o, (-0.10, -0.40, 0.58), (0.10, -0.27, 0.83), RUB)                           # the tap alcove
    bev(o, 0.01)
    for x in (-0.13, 0.13):
        for y in (-0.3, -0.03):
            cyl(0.015, (x, y, 0), (x, y, 0.013), RUB, 16, 0.002)
    for x, m in ((-0.045, HOT), (0.045, COLD)):
        cube((x - 0.016, -0.322, 0.785), (x + 0.016, -0.285, 0.831), TAP, 0.004)
        cyl(0.0065, (x, -0.31, 0.786), (x, -0.31, 0.77), TAP, 16, 0.001)
        cube((x - 0.014, -0.336, 0.79), (x + 0.014, -0.322, 0.826), m, 0.004)           # push paddle
    cube((-0.105, -0.36, 0.575), (0.105, -0.27, 0.598), TAP, 0.004)                     # drip tray and grille
    for i in range(8):
        cube((-0.095, -0.354 + i * 0.0105, 0.598), (0.095, -0.348 + i * 0.0105, 0.601), RUB)
    for x, m in ((-0.03, HOT), (0.0, COLD), (0.03, mat("Power", lin(0.2, 0.85, 0.3), 0.4, 0, 1.5))):
        cyl(0.004, (x, -0.33, 0.87), (x, -0.333, 0.87), m, 12)
    cube((-0.14, -0.333, 0.06), (0.14, -0.329, 0.52), BODY, 0.003)                      # cupboard door
    cube((-0.04, -0.334, 0.485), (0.04, -0.3325, 0.497), RUB)
    cyl(0.105, (0, yc, 0.98), (0, yc, 0.99), BODY, 32, 0.003)                           # bottle collar
    cyl(0.04, (0, yc, 0.99), (0, yc, 0.9905), RUB, 24)
    lathe([(0, 0.976), (0.026, 0.976), (0.028, 1.03), (0.04, 1.045), (0.09, 1.08), (0.125, 1.105), (0.135, 1.125),
           (0.135, 1.36), (0.13, 1.385), (0.115, 1.396), (0, 1.40)], BOTTLE, (0, yc, 0), 40)
    for z in (1.18, 1.24, 1.30):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.1345, minor_radius=0.004, major_segments=40, minor_segments=6,
                                         location=(0, yc, z))
        active(BOTTLE)
    save("lsw_water_dispenser", 0.32, 0.36, 1.40)


def pamphlet_rack():
    """Floor-standing leaflet rack: two square-tube rails leaning back on long feet, four tiers of three pockets
    (back plate, tray, low front lip, dividers), each pocket full of A5 leaflets (a Print face on each stack)."""
    FRAME, PRINT = mat("Frame", lin(0.17, 0.17, 0.18), 0.4, 0.3), mat("Print", lin(0.95, 0.95, 0.93), 0.6)
    PAPER, RUB = mat("Paper", lin(0.95, 0.95, 0.93), 0.8), rubber()
    th = radians(10)
    L = 1.50 / cos(th)
    for x in (-0.288, 0.288):
        o = cube((x - 0.008, -0.008, 0), (x + 0.008, 0.008, L), FRAME, 0.002)        # the rails
        place([o], (0, -0.272, 0), rx=-th)
        cube((x - 0.012, -0.30, 0.0), (x + 0.012, -0.022, 0.022), FRAME, 0.004)       # feet
        for y in (-0.30, -0.035):
            cube((x - 0.012, y, 0.0), (x + 0.012, y + 0.013, 0.023), RUB, 0.003)
    for i in range(4):
        zi = 0.12 + 0.348 * i
        k = len(made)
        cube((-0.285, 0, 0), (0.285, 0.004, 0.34 if i == 3 else 0.356), FRAME, 0.0015)   # back plate, up to the next
        cube((-0.285, -0.035, 0), (0.285, 0, 0.004), FRAME, 0.0015)                  # tray
        cube((-0.285, -0.039, 0), (0.285, -0.035, 0.07), FRAME, 0.0015)              # lip
        for x in (-0.0955, 0.0955):
            cube((x - 0.0015, -0.035, 0.004), (x + 0.0015, 0, 0.12), FRAME)
        for xc in (-0.19, 0.0, 0.19):
            cube((xc - 0.074, -0.03, 0.004), (xc + 0.074, -0.006, 0.214), PAPER, 0.001)
            screen_front(xc - 0.074, xc + 0.074, 0.004, 0.214, -0.0302, PRINT)
        place(since(k), (0, -0.2775 + zi * tan(th), zi), rx=-th)
    save("lsw_pamphlet_rack", 0.60, 0.30, 1.50)


def microwave():
    """Office microwave: white case on rubber feet, a lit cavity behind the door's tinted window, the turntable, a bar
    handle; a black control panel with display, keys, a dial and the door button; side vents."""
    BODY, GLASS, PANEL = mat("Body", lin(0.9, 0.9, 0.9), 0.4), mat("Glass", lin(0.06, 0.06, 0.07), 0.08, alpha=0.55), \
        mat("Panel", lin(0.1, 0.1, 0.11), 0.35)
    CAV, RUB, DISP = mat("Cavity", lin(0.75, 0.76, 0.74), 0.5), rubber(), mat("Display", lin(0.2, 0.9, 0.6), 0.4, 0, 2.5)
    o = cube((-0.25, -0.385, 0.012), (0.25, 0.0, 0.30), BODY)
    cutbox(o, (-0.225, -0.40, 0.05), (0.095, -0.07, 0.265), CAV)
    bev(o, 0.006)
    cyl(0.13, (-0.065, -0.23, 0.05), (-0.065, -0.23, 0.056), CAV, 32, 0.002)            # turntable
    for lo, hi in (((-0.247, -0.392, 0.016), (-0.21, -0.386, 0.296)), ((0.075, -0.392, 0.016), (0.115, -0.386, 0.296)),
                   ((-0.21, -0.392, 0.016), (0.075, -0.386, 0.06)), ((-0.21, -0.392, 0.255), (0.075, -0.386, 0.296))):
        cube(lo, hi, BODY, 0.002)                                                       # the door's frame
    cube((-0.21, -0.39, 0.06), (0.075, -0.387, 0.255), GLASS)
    pipe([(0.095, -0.392, 0.07), (0.095, -0.3935, 0.085), (0.095, -0.3935, 0.23), (0.095, -0.392, 0.245)], 0.0065, BODY, 0.01)
    cube((0.118, -0.392, 0.016), (0.247, -0.385, 0.296), PANEL, 0.003)                 # control panel
    cube((0.135, -0.3935, 0.243), (0.23, -0.392, 0.277), RUB, 0.001)
    cube((0.148, -0.394, 0.252), (0.217, -0.3935, 0.268), DISP)
    for c in range(3):
        for r in range(4):
            x, z = 0.1425 + 0.04 * c, 0.215 - 0.03 * r
            cube((x - 0.015, -0.3945, z - 0.01), (x + 0.015, -0.392, z + 0.01), CAV, 0.002)
    cyl(0.026, (0.1825, -0.392, 0.065), (0.1825, -0.399, 0.065), BODY, 32, 0.003)      # dial
    cube((0.1795, -0.3995, 0.072), (0.1855, -0.398, 0.088), RUB)
    cube((0.13, -0.3945, 0.024), (0.235, -0.392, 0.032), CAV, 0.001)                    # door button
    for x in (-0.21, 0.21):
        for y in (-0.05, -0.34):
            cyl(0.012, (x, y, 0), (x, y, 0.0125), RUB, 16, 0.002)
    for i in range(10):
        cube((0.2495, -0.30 + i * 0.022, 0.20), (0.2505, -0.29 + i * 0.022, 0.26), RUB)
    save("lsw_microwave", 0.50, 0.40, 0.30)


def forklift():
    """Compact electric counterbalance forklift, forks lowered at the front (-Y): counterweight and battery hood in
    safety orange, cushion tyres with lugs on white rims, operator deck, cowl, tilted steering wheel and levers,
    suspension seat, overhead guard with a beacon and work lights, a two-stage mast with lift and tilt cylinders,
    carriage, load backrest and two tapered forks."""
    BODY, MAST, TYRE = mat("Body", lin(0.95, 0.55, 0.08), 0.4), mat("Mast", lin(0.1, 0.1, 0.11), 0.45, 0.3), \
        mat("Tyre", lin(0.06, 0.06, 0.06), 0.8)
    SEAT, RIM, RUB = mat("Seat", lin(0.07, 0.07, 0.08), 0.55), mat("Rim", lin(0.85, 0.85, 0.83), 0.4), rubber()
    CHROME, LAMP = steel("Chrome", (0.82, 0.83, 0.85), 0.25), mat("Lamp", lin(1.0, 0.97, 0.9), 0.3, 0, 3.0)
    BEACON, TAIL = mat("Beacon", lin(1.0, 0.6, 0.1), 0.3, 0, 3.0), mat("Tail", lin(0.8, 0.08, 0.06), 0.3, 0, 1.0)

    def wheel(xc, yc, R, w, n):
        s = 1 if xc > 0 else -1
        cyl(R - 0.008, (xc - w / 2, yc, R), (xc + w / 2, yc, R), TYRE, 32, 0.02)
        cyl(R * 0.58, (xc + s * (w / 2 - 0.02), yc, R), (xc + s * (w / 2 + 0.004), yc, R), RIM, 24, 0.006)
        cyl(R * 0.2, (xc + s * w / 2, yc, R), (xc + s * (w / 2 + 0.012), yc, R), RIM, 16, 0.004)
        for j in range(6):
            a = 2 * pi * j / 6
            cyl(0.008, (xc + s * (w / 2 + 0.002), yc + R * 0.3 * cos(a), R + R * 0.3 * sin(a)),
                (xc + s * (w / 2 + 0.01), yc + R * 0.3 * cos(a), R + R * 0.3 * sin(a)), CHROME, 8)
        for j in range(n):
            o = cube((xc - w * 0.42, -0.022, R - 0.012), (xc + w * 0.42, 0.022, R), TYRE)      # tread lugs
            place([o], (0, yc, R), rx=2 * pi * j / n)

    for s in (-1, 1):
        wheel(s * 0.408, -1.02, 0.235, 0.16, 22)                                        # drive wheels
        wheel(s * 0.34, -0.28, 0.19, 0.12, 18)                                          # steer wheels
    prof = [(-0.42, 0.14), (0.0, 0.14), (0.0, 0.72)] + [(-0.24 + 0.24 * cos(radians(a)), 0.72 + 0.24 * sin(radians(a)))
                                                        for a in range(15, 91, 15)] + [(-0.42, 0.96)]
    o = xprism(prof, -0.48, 0.48, BODY)                                                 # counterweight, rounded back
    for s in (-1, 1):
        c = cyl(0.215, (s * 0.26, -0.28, 0.19), (s * 0.52, -0.28, 0.19), MAST, 32)
        cut(o, c)
    bev(o, 0.03)
    o = cube((-0.45, -1.22, 0.12), (0.45, -0.40, 0.44), MAST)                           # chassis
    for s in (-1, 1):
        cut(o, cyl(0.255, (s * 0.31, -1.02, 0.235), (s * 0.52, -1.02, 0.235), MAST, 32))
        cut(o, cyl(0.215, (s * 0.26, -0.28, 0.19), (s * 0.52, -0.28, 0.19), MAST, 32))
    bev(o, 0.008)
    cube((-0.44, -0.86, 0.44), (0.44, -0.40, 0.92), BODY, 0.03)                          # battery hood
    for s in (-1, 1):
        for i in range(5):
            cube((s * 0.4405 - 0.001, -0.78 + i * 0.07, 0.62), (s * 0.4405 + 0.001, -0.76 + i * 0.07, 0.80), RUB)
        ribbon([(s * 0.32, -1.02 + 0.27 * cos(radians(a)), 0.235 + 0.27 * sin(radians(a))) for a in range(15, 170, 10)],
               (s * 0.18, 0, 0), BODY, 0.008)                                           # front fenders
        cube((s * 0.32 - 0.03, -0.98, 0.20), (s * 0.32 + 0.03, -0.90, 0.24), MAST, 0.004)  # step
    cube((-0.32, -1.12, 0.40), (0.32, -0.86, 0.445), RUB, 0.004)                         # operator deck
    xprism([(-1.22, 0.44), (-1.08, 0.44), (-1.08, 0.98), (-1.12, 1.02), (-1.22, 1.00)], -0.32, 0.32, BODY, 0.01)  # cowl
    cube((-0.08, -1.17, 1.005), (0.08, -1.11, 1.035), RUB, 0.004)                        # display
    c0, c1 = Vector((0, -1.13, 1.0)), Vector((0, -1.02, 1.22))
    cyl(0.03, c0, c1, MAST, 16, 0.003)                                                  # steering column and wheel
    k = len(made)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.014, major_segments=32, minor_segments=8)
    active(RUB)
    for j in range(3):
        o = cube((0, -0.009, -0.006), (0.15, 0.009, 0.006), RUB)
        o.rotation_euler.z = radians(90 + 120 * j)
    cyl(0.035, (0, 0, -0.02), (0, 0, 0.02), RUB, 16, 0.004)
    cyl(0.012, (0.12, 0, 0), (0.12, 0, 0.05), RUB, 12, 0.003)                            # spinner knob
    place(since(k), c1, rx=-atan2(0.11, 0.22))
    for x in (0.16, 0.2, 0.24):                                                          # hydraulic levers
        cyl(0.006, (x, -1.14, 1.0), (x, -1.06, 1.16), MAST, 8)
        ball(0.017, (x, -1.06, 1.16), RUB, 12)
    cube((-0.22, -0.78, 0.92), (0.22, -0.44, 1.0), SEAT, 0.03)                           # seat
    k = len(made)
    cube((-0.21, -0.08, 0.0), (0.21, 0.0, 0.40), SEAT, 0.03)
    for s in (-1, 1):
        cube((s * 0.21 - 0.03, -0.16, 0.02), (s * 0.21 + 0.03, 0.0, 0.14), SEAT, 0.02)
    place(since(k), (0, -0.40, 0.98), rx=radians(-10))
    for s in (-1, 1):                                                                    # overhead guard
        cube((s * 0.40 - 0.03, -1.20, 0.50), (s * 0.40 + 0.03, -1.14, 2.09), MAST, 0.006)
        cube((s * 0.40 - 0.03, -0.40, 0.95), (s * 0.40 + 0.03, -0.34, 2.09), MAST, 0.006)
        cube((s * 0.40 - 0.03, -1.25, 2.05), (s * 0.40 + 0.03, -0.30, 2.11), MAST, 0.006)
        cube((s * 0.40 - 0.035, -1.24, 1.78), (s * 0.40 + 0.035, -1.20, 1.84), MAST, 0.004)  # work light
        cube((s * 0.40 - 0.03, -1.2415, 1.785), (s * 0.40 + 0.03, -1.239, 1.835), LAMP)
        cyl(0.017, (s * 0.40, -0.335, 1.15), (s * 0.40, -0.335, 1.45), RUB, 12, 0.003)  # grab handle
        cube((s * 0.40 - 0.05, -0.0015, 0.70), (s * 0.40 + 0.05, 0.0, 0.76), TAIL)      # tail lamps
    for y in (-1.25, -0.36):
        cube((-0.43, y, 2.05), (0.43, y + 0.06, 2.11), MAST, 0.006)
    for x in (-0.24, -0.08, 0.08, 0.24):
        cube((x - 0.02, -1.19, 2.07), (x + 0.02, -0.36, 2.10), MAST, 0.003)
    cyl(0.04, (0, -0.42, 2.11), (0, -0.42, 2.19), BEACON, 20, 0.008)
    cyl(0.045, (0, -0.42, 2.105), (0, -0.42, 2.12), MAST, 20, 0.003)
    for s in (-1, 1):                                                                    # mast
        x0, x1 = sorted((s * 0.22, s * 0.30))
        cube((x0, -1.34, 0.06), (x1, -1.26, 2.20), MAST, 0.004)
        x0, x1 = sorted((s * 0.15, s * 0.22))
        cube((x0, -1.335, 0.10), (x1, -1.265, 2.16), MAST, 0.004)
        cyl(0.035, (s * 0.25, -1.22, 0.12), (s * 0.25, -1.22, 1.75), MAST, 20, 0.004)  # lift cylinders
        cyl(0.022, (s * 0.25, -1.22, 1.75), (s * 0.25, -1.22, 2.14), CHROME, 16)
        cube((s * 0.25 - 0.03, -1.25, 2.12), (s * 0.25 + 0.03, -1.19, 2.15), MAST, 0.003)
        p0, p1 = Vector((s * 0.325, -1.12, 0.62)), Vector((s * 0.325, -1.30, 0.82))      # tilt cylinders
        cyl(0.03, p0, p0.lerp(p1, 0.6), MAST, 16, 0.003)
        cyl(0.018, p0.lerp(p1, 0.6), p1, CHROME, 12)
        cube((s * 0.18 - 0.012, -1.345, 0.5), (s * 0.18 + 0.012, -1.335, 1.9), RUB)    # chains
    cube((-0.22, -1.32, 2.10), (0.22, -1.27, 2.18), MAST, 0.004)
    cube((-0.22, -1.32, 0.38), (0.22, -1.27, 0.46), MAST, 0.004)
    for z0 in (0.06, 0.42):                                                              # carriage and backrest
        cube((-0.46, -1.39, z0), (0.46, -1.34, z0 + 0.08), MAST, 0.004)
    for x in (-0.40, -0.24, -0.08, 0.08, 0.24, 0.40):
        cube((x - 0.015, -1.38, 0.50), (x + 0.015, -1.35, 1.15), MAST, 0.003)
    cube((-0.44, -1.385, 1.12), (0.44, -1.345, 1.17), MAST, 0.004)
    for x in (-0.27, 0.27):                                                              # forks
        cube((x - 0.05, -1.42, 0.02), (x + 0.05, -1.38, 0.52), MAST, 0.004)
        cube((x - 0.05, -1.40, 0.46), (x + 0.05, -1.335, 0.52), MAST, 0.004)
        xprism([(-1.38, 0.004), (-2.04, 0.004), (-2.10, 0.012), (-2.10, 0.02), (-1.96, 0.04), (-1.38, 0.04)],
               x - 0.05, x + 0.05, MAST, 0.004)
    save("lsw_forklift", 1.00, 2.10, 2.20)


def pallet():
    """A 1200 x 1000 wooden pallet (bottom boards, nine blocks, stringer boards, seven deck boards) loaded with four
    taped cartons in two layers, stretch-wrapped, the wrap torn open on the front with a flap hanging and its edge
    rolled into a rope."""
    WOOD, CARTON = mat("Wood", lin(0.74, 0.6, 0.42), 0.8), mat("Carton", lin(0.62, 0.46, 0.29), 0.85)
    WRAP, TAPE, RUB = mat("Wrap", lin(0.88, 0.92, 0.95), 0.15, alpha=0.22), mat("Tape", lin(0.72, 0.56, 0.34), 0.3), rubber()
    for y in (-0.95, -0.5, -0.05):
        cube((-0.6, y - 0.05, 0), (0.6, y + 0.05, 0.022), WOOD, 0.003)                   # bottom boards
        for x, w in ((-0.55, 0.1), (0.0, 0.145), (0.55, 0.1)):
            cube((x - w / 2, y - 0.05, 0.022), (x + w / 2, y + 0.05, 0.1), WOOD, 0.004)  # blocks
    for x, w in ((-0.55, 0.1), (0.0, 0.145), (0.55, 0.1)):
        cube((x - w / 2, -1.0, 0.1), (x + w / 2, 0.0, 0.122), WOOD, 0.003)               # stringer boards
    ws = [0.145, 0.1, 0.1, 0.145, 0.1, 0.1, 0.145]
    gap, y = (1.0 - sum(ws)) / 6, -1.0
    for w in ws:
        cube((-0.6, y, 0.122), (0.6, y + w, 0.144), WOOD, 0.003)                         # deck boards
        y += w + gap
    for c, sz, rz in (((-0.2975, -0.5, 0.144), (0.97, 0.585, 0.40), 90.3), ((0.2975, -0.5, 0.144), (0.97, 0.585, 0.40), 89.6),
                      ((-0.295, -0.497, 0.544), (0.96, 0.58, 0.401), 90.0), ((0.299, -0.503, 0.544), (0.955, 0.578, 0.401), 90.8)):
        tape_box(c, sz, CARTON, TAPE, RUB, radians(rz))
    # the wrap: a film round the stack, wavy, folded over the top edge, the front torn open
    X, Y0, Y1, rad = 0.597, -0.992, -0.008, 0.025
    path = []
    out = rrect(-X, X, Y0, Y1, rad, 3)
    for (ax, ay), (bx, by) in zip(out, out[1:] + out[:1]):
        n = max(1, int(sqrt((bx - ax) ** 2 + (by - ay) ** 2) / 0.03))
        path += [(ax + (bx - ax) * t / n, ay + (by - ay) * t / n) for t in range(n)]
    zs = [0.15 + 0.04 * i for i in range(20)] + [0.935, 0.9475]
    bm = bmesh.new()
    grid = []
    for i, (px, py) in enumerate(path):
        cx, cy = px / X * (X - 0.03), -0.5 + (py + 0.5) / 0.492 * 0.462       # the same point pulled in over the top
        col = []
        for j, z in enumerate(zs):
            w = 0.002 * sin(17 * px + 9 * py + 23 * z) * sin(6 * px - 11 * z + 2 * py)
            k = 1 + w / 0.6
            if j == len(zs) - 1:
                col.append(bm.verts.new((cx, cy, z)))
            else:
                col.append(bm.verts.new((px * k, -0.5 + (py + 0.5) * k, z)))
        grid.append(col)
    for i in range(len(grid)):
        a, b = grid[i], grid[(i + 1) % len(grid)]
        for j in range(len(zs) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    o = mesh_obj(bm, WRAP)
    tc, ta, tb = Vector((0.30, 0.0, 0.62)), 0.13, 0.24          # the tear: a ragged split on the front face

    def rim(t):
        r = 1 + 0.09 * sin(3 * t + 1) + 0.07 * sin(7 * t + 0.4) + 0.05 * sin(13 * t + 2) + 0.03 * sin(23 * t)
        return Vector((tc.x + ta * r * cos(t), 0, tc.z + tb * r * sin(t)))
    hole = [rim(2 * pi * k / 64) for k in range(64)]
    c = solid([(p.x, -1.05, p.z) for p in hole], (0, 0.1, 0), WRAP)
    md = o.modifiers.new("cut", "BOOLEAN")
    md.operation, md.object, md.solver = "DIFFERENCE", c, "EXACT"
    md.use_hole_tolerant = True
    made.remove(c)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    bpy.data.objects.remove(c)
    yf = Y0 - 0.0005
    pipe([(p.x, yf - 0.0015, p.z) for p in hole], 0.0022, WRAP, closed=True, sides=6)   # the rolled edge
    bm = bmesh.new()                                                                  # the flap, hanging off the bottom
    cols = []
    for i in range(9):
        t = 2 * pi * (0.62 + 0.26 * i / 8)
        top = rim(t)
        L = 0.16 + 0.05 * sin(3.1 * i)
        cols.append([bm.verts.new((top.x, yf - 0.002 - 0.0055 * sin(pi * 0.6 * s), top.z - L * s)) for s in (0, 0.25, 0.5, 0.75, 1.0)])
    for a, b in zip(cols, cols[1:]):
        for j in range(4):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    mesh_obj(bm, WRAP)
    save("lsw_pallet", 1.20, 1.00, 0.95)


def roller_shutter():
    """Loading-dock roller shutter, closed: galvanised guide channels with fixings, the coil box hood with its joints,
    a curtain of curved interlocking slats, the bottom bar with its rubber seal, two lift handles, a lock and a padlock."""
    SLAT, FRAME, BAR = steel("Slat", (0.66, 0.68, 0.69), 0.4), steel("Frame", (0.58, 0.6, 0.61), 0.4), \
        steel("Bar", (0.74, 0.75, 0.77), 0.35)
    RUB, LOCK = rubber(), mat("Lock", lin(0.78, 0.6, 0.3), 0.35, 0.35)
    for s in (-1, 1):
        def X(a, b):
            return sorted((s * a, s * b))
        cube((X(1.488, 1.50)[0], -0.11, 0), (X(1.488, 1.50)[1], 0, 2.63), FRAME, 0.002)      # web
        cube((X(1.43, 1.50)[0], -0.11, 0), (X(1.43, 1.50)[1], -0.098, 2.63), FRAME, 0.002)   # flanges
        cube((X(1.43, 1.50)[0], -0.012, 0), (X(1.43, 1.50)[1], 0.0, 2.63), FRAME, 0.002)
        for z in (0.25, 0.95, 1.65, 2.35):
            cyl(0.008, (s * 1.465, -0.11, z), (s * 1.465, -0.115, z), FRAME, 6)
    prof = [(0, 2.62), (-0.20, 2.62)] + [(-0.20 - 0.10 * sin(radians(a)), 2.72 - 0.10 * cos(radians(a))) for a in range(15, 90, 15)] + \
        [(-0.30, 2.72), (-0.30, 3.0), (0, 3.0)]
    xprism(prof, -1.5, 1.5, FRAME, 0.004)                                              # the hood
    cube((-1.45, -0.075, 2.6185), (1.45, -0.035, 2.6205), RUB)                         # the curtain's slot
    for x in (-0.5, 0.5):                                                              # hood joints
        cube((x - 0.02, -0.3025, 2.72), (x + 0.02, -0.299, 3.0), FRAME, 0.001)
    p, n, yc = 0.0775, 33, -0.05
    pts = []
    for k in range(n):
        z0 = 0.07 + k * p
        pts += [(yc, z0), (yc - 0.006, z0 + 0.008), (yc - 0.011, z0 + 0.02), (yc - 0.013, z0 + 0.0385),
                (yc - 0.011, z0 + 0.057), (yc - 0.006, z0 + 0.069), (yc - 0.001, z0 + 0.0745), (yc + 0.003, z0 + 0.0765)]
    ribbon([(-1.465, y, z) for y, z in pts], (2.93, 0, 0), SLAT, 0.0012)               # the curtain
    cube((-1.465, -0.075, 0.012), (1.465, -0.03, 0.03), BAR, 0.003)                   # bottom bar
    cube((-1.465, -0.068, 0.03), (1.465, -0.035, 0.075), BAR, 0.004)
    cube((-1.465, -0.062, 0.0), (1.465, -0.042, 0.013), RUB, 0.003)                   # seal
    for x in (-0.7, 0.7):                                                              # lift handles
        pipe([(x - 0.07, -0.068, 0.045), (x - 0.07, -0.098, 0.05), (x + 0.07, -0.098, 0.05), (x + 0.07, -0.068, 0.045)],
             0.0075, BAR, 0.015, sides=10)
    cyl(0.013, (0, -0.068, 0.052), (0, -0.075, 0.052), BAR, 20, 0.002)                 # lock and keyway
    cube((-0.0015, -0.0755, 0.045), (0.0015, -0.0745, 0.059), RUB)
    cube((1.33, -0.075, 0.015), (1.37, -0.068, 0.065), BAR, 0.002)                     # hasp and padlock
    bpy.ops.mesh.primitive_torus_add(major_radius=0.014, minor_radius=0.003, major_segments=16, minor_segments=6,
                                     location=(1.35, -0.082, 0.05), rotation=(0, radians(90), 0))
    active(BAR)
    cube((1.33, -0.092, 0.0), (1.37, -0.074, 0.04), LOCK, 0.004)
    save("lsw_roller_shutter", 3.00, 0.30, 3.00)


def longspan():
    """Warehouse longspan shelving bay: four slotted blue uprights on base plates, braced end frames, orange step
    beams front and back at three levels with their end connectors, chipboard decks, mixed taped cartons on the lower
    two decks."""
    FRAME, UP = mat("Frame", lin(0.95, 0.42, 0.06), 0.4, 0.2), mat("Upright", lin(0.22, 0.38, 0.62), 0.4, 0.2)
    DECK, CARTON = mat("Deck", lin(0.76, 0.63, 0.46), 0.8), mat("Carton", lin(0.62, 0.46, 0.29), 0.85)
    TAPE, RUB = mat("Tape", lin(0.72, 0.56, 0.34), 0.3), rubber()
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.90, sx * 0.85))
        xc = sx * 0.875
        for y0 in (-0.60, -0.05):
            cube((x0, y0, 0.006), (x1, y0 + 0.05, 2.0), UP, 0.002)
            cube(sorted((sx * 0.90, sx * 0.83))[:1] + [y0, 0.0], sorted((sx * 0.90, sx * 0.83))[1:] + [y0 + 0.05, 0.006], UP)
            cyl(0.008, (sx * 0.845, y0 + 0.025, 0.006), (sx * 0.845, y0 + 0.025, 0.016), UP, 6)
            for k in range(37):
                z = 0.09 + k * 0.05
                cube((xc - 0.006, y0 - 0.0006 if y0 < -0.3 else y0 + 0.05, z),
                     (xc + 0.006, y0 if y0 < -0.3 else y0 + 0.0506, z + 0.022), RUB)
        for z in (0.12, 1.05, 1.94):                                                    # end frame bracing
            cube((xc - 0.012, -0.55, z), (xc + 0.012, -0.05, z + 0.03), UP, 0.002)
        for z0, z1, ya, yb in ((0.15, 1.05, -0.55, -0.05), (1.08, 1.94, -0.05, -0.55)):
            cyl(0.011, (xc, ya, z0), (xc, yb, z1), UP, 8)
    for zl in (0.15, 0.85, 1.55):
        for yb, ys in ((-0.60, -0.555), (-0.045, 0.0)):
            cube((-0.85, yb, zl - 0.11), (0.85, ys, zl), FRAME, 0.003)                    # beam
            ledge = (-0.555, -0.54) if yb < -0.3 else (-0.06, -0.045)
            cube((-0.85, ledge[0], zl - 0.11), (0.85, ledge[1], zl - 0.018), FRAME, 0.002)   # its step
            for sx in (-1, 1):
                x0, x1 = sorted((sx * 0.85, sx * 0.80))
                cube((x0, min(yb, ledge[0]), zl - 0.13), (x1, max(ys, ledge[1]), zl - 0.10), FRAME, 0.002)  # connector
        for x0, x1 in ((-0.848, -0.2845), (-0.2825, 0.2825), (0.2845, 0.848)):
            cube((x0, -0.554, zl - 0.018), (x1, -0.046, zl), DECK, 0.002)                # chipboard decks
    for (x, y, z), sz, rz in (((-0.53, -0.30, 0.15), (0.58, 0.46, 0.46), 1.0), ((0.05, -0.32, 0.15), (0.50, 0.40, 0.40), -2.0),
                              ((0.04, -0.30, 0.55), (0.40, 0.34, 0.26), 4.0), ((0.57, -0.30, 0.15), (0.46, 0.46, 0.52), 0.0),
                              ((-0.62, -0.30, 0.85), (0.36, 0.30, 0.30), 2.0), ((-0.62, -0.31, 1.15), (0.33, 0.28, 0.22), -3.0),
                              ((-0.22, -0.28, 0.85), (0.38, 0.44, 0.36), 0.0), ((0.17, -0.33, 0.85), (0.30, 0.25, 0.25), 6.0),
                              ((0.55, -0.30, 0.85), (0.50, 0.42, 0.42), -1.0)):
        tape_box((x, y, z), sz, CARTON, TAPE, RUB, radians(rz))
    save("lsw_longspan", 1.80, 0.60, 2.00)


def crac():
    """Precision air-conditioning unit for a server room: off-white cabinet on a black base frame, a full-width
    louvred intake panel on top, two doors with louvred grilles low down, quarter-turn latches, hinges, and the
    controller's small display with its keys at eye level."""
    BODY, GRILLE, SCREEN = mat("Body", lin(0.86, 0.87, 0.86), 0.45), mat("Grille", lin(0.3, 0.31, 0.33), 0.5), \
        mat("Screen", lin(0.04, 0.06, 0.08), 0.15)
    RUB = rubber()
    cube((-0.40, -0.58, 0.05), (0.40, 0.0, 1.90), BODY, 0.004)
    cube((-0.39, -0.56, 0.0), (0.39, -0.01, 0.05), RUB, 0.002)

    def louvres(x0, x1, z0, z1):
        cube((x0, -0.5948, z0), (x1, -0.5942, z1), RUB)
        for lo, hi in (((x0 - 0.012, -0.597, z0 - 0.012), (x1 + 0.012, -0.594, z0)), ((x0 - 0.012, -0.597, z1), (x1 + 0.012, -0.594, z1 + 0.012)),
                       ((x0 - 0.012, -0.597, z0), (x0, -0.594, z1)), ((x1, -0.597, z0), (x1 + 0.012, -0.594, z1))):
            cube(lo, hi, GRILLE, 0.001)
        n = int((z1 - z0) / 0.025)
        for i in range(n):
            o = cube((x0, -0.008, -0.0015), (x1, 0.008, 0.0015), GRILLE)
            place([o], (0, -0.5915, z0 + (i + 0.5) * (z1 - z0) / n), rx=radians(35))

    cube((-0.398, -0.594, 1.358), (0.398, -0.58, 1.895), BODY, 0.003)                   # upper intake panel
    louvres(-0.36, 0.36, 1.41, 1.85)
    for x0, x1 in ((-0.398, -0.0015), (0.0015, 0.398)):                                # doors
        cube((x0, -0.594, 0.055), (x1, -0.58, 1.355), BODY, 0.003)
        louvres(x0 + 0.04, x1 - 0.04, 0.11, 0.41)
        xl = x1 - 0.035 if x0 < 0 else x0 + 0.035
        cyl(0.014, (xl, -0.594, 0.80), (xl, -0.599, 0.80), GRILLE, 20, 0.002)
        cube((xl - 0.002, -0.6, 0.792), (xl + 0.002, -0.599, 0.808), RUB)
        xh = x0 + 0.004 if x0 < 0 else x1 - 0.004
        for z in (0.25, 1.15):
            cyl(0.006, (xh, -0.595, z), (xh, -0.595, z + 0.06), GRILLE, 12)
    cube((0.10, -0.597, 1.12), (0.30, -0.594, 1.27), RUB, 0.003)                       # controller
    screen_front(0.115, 0.235, 1.165, 1.255, -0.5972, SCREEN)
    for i in range(4):
        cube((0.25, -0.5975, 1.24 - 0.03 * i), (0.285, -0.596, 1.258 - 0.03 * i), GRILLE, 0.001)
    cube((0.115, -0.5975, 1.135), (0.235, -0.596, 1.15), GRILLE, 0.001)
    cube((-0.37, -0.5955, 1.37), (-0.25, -0.594, 1.395), GRILLE, 0.001)                # badge
    save("lsw_crac", 0.80, 0.60, 1.90)


def suppression():
    """Gas fire-suppression cylinder: red, on a foot ring, two wall straps on a bracket; brass valve with its pressure
    gauge, solenoid actuator and manual lever with safety pin, braided discharge hose to the wall pipe, a label."""
    CYL, VALVE, LABEL = mat("Cylinder", lin(0.75, 0.08, 0.06), 0.35), mat("Valve", lin(0.78, 0.62, 0.32), 0.35, 0.35), \
        mat("Label", lin(0.95, 0.94, 0.9), 0.6)
    STRAP, RUB, DIAL = steel("Strap", (0.6, 0.62, 0.64), 0.4), rubber(), mat("Dial", lin(0.95, 0.95, 0.93), 0.4)
    yc, r = -0.20, 0.15
    lathe([(0.12, 0.0), (0.135, 0.0), (0.135, 0.05), (0.12, 0.05), (0.12, 0.0)], CYL, (0, yc, 0), 40)   # foot ring
    lathe([(0, 0.04), (0.09, 0.045), (0.13, 0.065), (0.148, 0.10), (r, 0.13), (r, 1.12), (0.148, 1.16), (0.135, 1.20),
           (0.11, 1.235), (0.075, 1.26), (0.045, 1.272), (0, 1.275)], CYL, (0, yc, 0), 40)
    lathe([(r + 0.0008, 0.55), (r + 0.0008, 0.85)], LABEL, (0, yc, 0), 40, arc=(radians(-145), radians(-35)))
    for z in (0.33, 0.93):                                                             # straps and bracket
        lathe([(r + 0.002, z), (r + 0.002, z + 0.04)], STRAP, (0, yc, 0), 40, solidify=0.003)
        for sx in (-1, 1):
            cube(sorted((sx * 0.145, sx * 0.175))[:1] + [-0.055, z], sorted((sx * 0.145, sx * 0.175))[1:] + [-0.012, z + 0.04], STRAP, 0.003)
            cyl(0.006, (sx * 0.16, -0.055, z + 0.02), (sx * 0.16, -0.062, z + 0.02), STRAP, 8)
        cube((-0.175, -0.012, z - 0.03), (0.175, 0.0, z + 0.07), STRAP, 0.003)
    cyl(0.04, (0, yc, 1.265), (0, yc, 1.30), VALVE, 24, 0.003)                          # neck, valve
    cube((-0.05, yc - 0.045, 1.30), (0.05, yc + 0.045, 1.39), VALVE, 0.008)
    cyl(0.022, (0.05, yc, 1.345), (0.085, yc, 1.345), VALVE, 16, 0.003)
    cyl(0.035, (0, yc - 0.045, 1.35), (0, yc - 0.07, 1.35), VALVE, 24, 0.003)            # gauge
    cyl(0.03, (0, yc - 0.07, 1.35), (0, yc - 0.0705, 1.35), DIAL, 24)
    cube((-0.001, yc - 0.0712, 1.348), (0.02, yc - 0.0706, 1.352), RUB)
    cyl(0.04, (0, yc, 1.39), (0, yc, 1.46), RUB, 24, 0.004)                              # actuator
    cyl(0.03, (0, yc, 1.46), (0, yc, 1.475), CYL, 24, 0.003)
    cube((-0.065, yc - 0.012, 1.40), (-0.04, yc + 0.012, 1.45), VALVE, 0.003)            # manual lever, pin
    bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.002, major_segments=16, minor_segments=6,
                                     location=(-0.072, yc - 0.02, 1.42), rotation=(radians(90), 0, 0))
    active(DIAL)
    pipe([(0, yc, 1.47), (0, yc, 1.49), (0, -0.035, 1.49), (0, -0.035, 1.47)], 0.0075, RUB, 0.02, sides=10)   # conduit
    cube((-0.04, -0.03, 1.40), (0.04, 0.0, 1.48), STRAP, 0.004)                           # its junction box
    pipe([(0.085, yc, 1.345), (0.125, yc, 1.345), (0.135, -0.12, 1.40), (0.135, -0.04, 1.40)], 0.011, STRAP, 0.04)
    cyl(0.018, (0.135, -0.04, 1.40), (0.135, -0.01, 1.40), VALVE, 16, 0.003)             # the elbow into the wall
    cyl(0.032, (0.135, -0.01, 1.40), (0.135, 0.0, 1.40), STRAP, 20, 0.002)
    save("lsw_suppression", 0.35, 0.35, 1.50)


def guestbook_stand():
    """Funeral-parlour guestbook lectern in dark wood: stepped plinth, column, the head under a sloped desk with a
    book stop, an open guestbook in a leather cover (its two pages one Page print face, v up the slope) and a pen."""
    WOOD, PAGE = mat("Wood", lin(0.30, 0.18, 0.11), 0.45), mat("Page", lin(0.97, 0.96, 0.92), 0.7)
    COVER, PAPER, RUB = mat("Cover", lin(0.14, 0.05, 0.05), 0.5), mat("Paper", lin(0.95, 0.94, 0.9), 0.8), rubber()
    CHROME = steel("Chrome", (0.8, 0.81, 0.83), 0.25)
    cube((-0.18, -0.32, 0.0), (0.18, -0.03, 0.035), WOOD, 0.006)                       # plinth
    cube((-0.15, -0.295, 0.035), (0.15, -0.055, 0.055), WOOD, 0.005)
    cube((-0.11, -0.25, 0.055), (0.11, -0.10, 0.86), WOOD, 0.006)                      # column
    cube((-0.075, -0.2535, 0.12), (0.075, -0.249, 0.80), WOOD, 0.002)                 # its raised front panel
    cube((-0.12, -0.26, 0.055), (0.12, -0.09, 0.085), WOOD, 0.006)                     # base and top mouldings
    a, L, yb, zb, T = radians(20), 0.362, -0.003, 1.05, 0.025

    def under(y):                                      # the desk's underside height above an absolute y
        t = (y - yb - T * sin(a)) / cos(a)
        return zb + t * sin(a) - T * cos(a) - 0.001
    xprism([(-0.27, 0.84), (-0.05, 0.84), (-0.05, under(-0.05)), (-0.27, under(-0.27))], -0.15, 0.15, WOOD, 0.004)
    k = len(made)
    cube((-0.20, -L, -T), (0.20, 0, 0), WOOD, 0.004)                                   # the desk, built flat
    cube((-0.19, -L, 0), (0.19, -L + 0.012, 0.016), WOOD, 0.003)                       # book stop
    yo = -L + 0.02
    for x0, x1 in ((-0.187, -0.002), (0.002, 0.187)):
        cube((x0, yo, 0), (x1, yo + 0.262, 0.004), COVER, 0.0015)                       # covers
        cube((x0 + 0.007 if x0 < 0 else x0 + 0.002, yo + 0.006, 0.004), (x1 - 0.002 if x0 < 0 else x1 - 0.007, yo + 0.256, 0.012), PAPER, 0.001)
    cyl(0.005, (0, yo + 0.004, 0.004), (0, yo + 0.258, 0.004), COVER, 12)               # spine
    screen(-0.18, 0.18, yo + 0.006, yo + 0.256, PAGE, 0.0122)
    p0, p1 = Vector((0.06, yo + 0.05, 0.0168)), Vector((0.16, yo + 0.14, 0.0168))
    cyl(0.0045, p0, p1, RUB, 12, 0.001)                                                 # the pen, its tip and clip
    cyl(0.0045, p0, p0 + (p0 - p1).normalized() * 0.012, CHROME, 12, r2=0.0008)
    cube((-0.0012, 0, -0.0012), (0.0012, 0.04, 0.0012), CHROME)
    made[-1].location = p1 + Vector((0, 0, 0.0045)) - (p1 - p0).normalized() * 0.045
    made[-1].rotation_euler.z = atan2(p1.y - p0.y, p1.x - p0.x) - pi / 2
    place(since(k), (0, yb, zb), rx=a)
    save("lsw_guestbook_stand", 0.40, 0.35, 1.05)


def floor_lamp():
    """Floor lamp: a heavy round base, a slim pole with a coupling, a fabric drum shade with bound rims on a spider
    fitter, the bulb in its socket, a cord with a foot switch running to the wall."""
    BASE, SHADE = mat("Base", lin(0.55, 0.45, 0.30), 0.35, 0.35), mat("Shade", lin(0.9, 0.86, 0.77), 0.9)
    BULB, RUB = mat("Bulb", lin(1.0, 0.9, 0.7), 0.3, 0, 4.0), rubber()
    c = (0, -0.20, 0)
    lathe([(0, 0), (0.138, 0), (0.14, 0.004), (0.14, 0.016), (0.132, 0.024), (0.04, 0.03), (0.03, 0.045), (0, 0.045)], BASE, c, 48)
    cyl(0.0095, (0, -0.2, 0.04), (0, -0.2, 1.585), BASE, 16)
    cyl(0.013, (0, -0.2, 0.80), (0, -0.2, 0.84), BASE, 16, 0.002)
    cyl(0.017, (0, -0.2, 1.585), (0, -0.2, 1.645), BASE, 20, 0.002)                    # socket and bulb
    ball(0.03, (0, -0.2, 1.68), BULB, 20)
    lathe([(0.197, 1.502), (0.197, 1.797)], SHADE, c, 64, solidify=0.002)               # drum shade and rims
    for z in (1.5025, 1.7965):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.197, minor_radius=0.0028, major_segments=64, minor_segments=6,
                                         location=(0, -0.2, z))
        active(SHADE)
    cyl(0.022, (0, -0.2, 1.64), (0, -0.2, 1.645), BASE, 20)                              # spider fitter
    for k in range(3):
        t = radians(90 + 120 * k)
        cyl(0.0018, (0.022 * cos(t), -0.2 + 0.022 * sin(t), 1.642), (0.195 * cos(t), -0.2 + 0.195 * sin(t), 1.79), BASE, 6)
    pipe([(0.0, -0.065, 0.004), (0.0, -0.03, 0.003), (0.03, -0.03, 0.003), (0.16, -0.012, 0.003), (0.19, 0.0, 0.003)],
         0.0028, RUB, 0.02, sides=6)
    cube((0.045, -0.05, 0.0), (0.095, -0.012, 0.02), RUB, 0.006)                        # foot switch
    save("lsw_floor_lamp", 0.40, 0.40, 1.80)


def bp_kiosk():
    """Self-service blood-pressure kiosk: a pedestal on a plinth with a coloured band, a console with its sloped
    front, the arm-cuff tunnel (moulded lip, padded lining) angled up into it with an elbow rest, the screen tilted
    up on the head above, start and stop buttons, and the receipt slot with a slip in it."""
    BODY, SCREEN, CUFF = mat("Body", lin(0.93, 0.93, 0.92), 0.4), mat("Screen", lin(0.03, 0.05, 0.06), 0.15), \
        mat("Cuff", lin(0.15, 0.22, 0.36), 0.8)
    RUB, PAPER, GO = rubber(), mat("Paper", lin(0.96, 0.96, 0.94), 0.8), mat("Start", lin(0.2, 0.7, 0.35), 0.4)
    cube((-0.22, -0.48, 0.0), (0.22, -0.06, 0.04), RUB, 0.004)                         # plinth
    cube((-0.24, -0.50, 0.04), (0.24, -0.04, 0.66), BODY, 0.03)                        # pedestal and its band
    cube((-0.2405, -0.5005, 0.50), (0.2405, -0.0395, 0.53), CUFF, 0.002)
    xprism([(0.0, 0.64), (-0.56, 0.64), (-0.60, 0.68), (-0.60, 0.72), (-0.50, 0.92), (0.0, 0.92)], -0.30, 0.30, BODY, 0.015)
    xprism([(-0.46, 0.90), (-0.06, 0.90), (-0.06, 1.10), (-0.38, 1.10)], -0.24, 0.24, BODY, 0.015)   # the head
    k = len(made)                                                                     # the cuff tunnel
    lathe([(0.085, 0.0), (0.1, -0.007), (0.112, -0.003), (0.117, 0.012), (0.117, 0.30)], BODY, steps=40)
    lathe([(0.085, 0.0), (0.079, 0.012), (0.079, 0.29), (0.0, 0.29)], CUFF, steps=40)
    place(since(k), (0, -0.64, 0.80), rx=radians(-75))
    cube((-0.09, -0.70, 0.655), (0.09, -0.60, 0.695), CUFF, 0.012)                      # elbow rest
    a = atan2(0.08, 0.20)                                                              # the screen, on the head's face
    k = len(made)
    cube((-0.19, -0.098, -0.004), (0.19, 0.098, 0.001), RUB, 0.003)
    screen(-0.17, 0.17, -0.085, 0.085, SCREEN, 0.0013)
    n = Vector((0, -cos(a), sin(a)))
    place(since(k), Vector((0, -0.42, 1.0)) + n * 0.001, rx=pi / 2 - a)
    for x, m in ((-0.21, GO), (-0.15, RUB)):                                          # start, stop
        cyl(0.02, (x, -0.555, 0.80), (x, -0.57, 0.795), m, 24, 0.003)
    cube((0.14, -0.548, 0.845), (0.25, -0.538, 0.857), RUB, 0.002)                    # receipt slot and slip
    cube((0.16, -0.553, 0.80), (0.23, -0.549, 0.852), PAPER)
    save("lsw_bp_kiosk", 0.60, 0.70, 1.10)


def mesh_fence():
    """Lab test-area fence panel: two yellow 60 x 40 posts on bolted foot plates with caps, a black panel of 20 x 100
    welded mesh in a square-tube frame, clamped to the posts."""
    FRAME, MESH, RUB = mat("Frame", lin(0.95, 0.75, 0.08), 0.4, 0.2), mat("Mesh", lin(0.08, 0.08, 0.09), 0.45, 0.3), rubber()
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.19, s * 1.25))
        cube((x0, -0.045, 0.008), (x1, -0.005, 1.19), FRAME, 0.003)                     # post
        cube((x0, -0.046, 1.19), (x1, -0.004, 1.20), RUB, 0.003)                        # cap
        f0, f1 = sorted((s * 1.13, s * 1.25))
        cube((f0, -0.05, 0.0), (f1, 0.0, 0.008), FRAME, 0.002)                           # foot plate
        cyl(0.007, (s * 1.155, -0.025, 0.008), (s * 1.155, -0.025, 0.016), FRAME, 6)    # anchor bolt
        cyl(0.004, (s * 1.155, -0.025, 0.016), (s * 1.155, -0.025, 0.024), FRAME, 8)
        for z in (0.30, 1.00):                                                          # clamps
            c0, c1 = sorted((s * 1.168, s * 1.192))
            cube((c0, -0.04, z - 0.025), (c1, -0.01, z + 0.025), MESH, 0.002)
            cyl(0.005, (s * 1.18, -0.04, z), (s * 1.18, -0.044, z), MESH, 6)
    for lo, hi in (((-1.175, -0.035, 0.15), (1.175, -0.015, 0.17)), ((-1.175, -0.035, 1.13), (1.175, -0.015, 1.15)),
                   ((-1.175, -0.035, 0.17), (-1.155, -0.015, 1.13)), ((1.155, -0.035, 0.17), (1.175, -0.015, 1.13))):
        cube(lo, hi, MESH, 0.002)                                                        # panel frame
    n = 115
    for i in range(n):
        x = -1.14 + 2.28 * i / (n - 1)
        cube((x - 0.0015, -0.0275, 0.17), (x + 0.0015, -0.0245, 1.13), MESH)
    for i in range(10):
        z = 0.218 + 0.1 * i
        cube((-1.155, -0.0245, z - 0.0015), (1.155, -0.0215, z + 0.0015), MESH)
    save("lsw_mesh_fence", 2.50, 0.05, 1.20)


def esd_bench():
    """Electronics workbench: light-grey steel frame on levelling feet, uprights at the back to a top beam, a laminate
    top at 0.85 with a blue ESD mat and its earth cord, an overhead shelf at 1.30 on gussets with a socket strip under
    its front edge, and an oscilloscope on the mat (screen with its trace, knobs, keys, BNC inputs, probe lead)."""
    FRAME, TOP, MATm = mat("Frame", lin(0.72, 0.73, 0.74), 0.4, 0.25), mat("Top", lin(0.82, 0.82, 0.8), 0.5), \
        mat("Mat", lin(0.2, 0.42, 0.72), 0.75)
    SCOPE, RUB, SOCK = mat("Scope", lin(0.78, 0.79, 0.8), 0.45), rubber(), mat("Socket", lin(0.96, 0.96, 0.95), 0.4)
    DISP, TRACE = mat("Display", lin(0.05, 0.07, 0.1), 0.2, 0, 0.4), mat("Trace", lin(1.0, 0.85, 0.1), 0.3, 0, 4.0)
    CHROME, STRIP = steel("Chrome", (0.8, 0.81, 0.83), 0.25), steel("Strip", (0.8, 0.81, 0.82), 0.35)
    for sx in (-1, 1):
        xc = sx * 0.855
        cube((xc - 0.025, -0.74, 0.03), (xc + 0.025, -0.02, 0.08), FRAME, 0.004)          # foot beam
        for y in (-0.71, -0.05):
            cyl(0.022, (xc, y, 0.0), (xc, y, 0.012), RUB, 16, 0.003)                       # levelling feet
            cyl(0.006, (xc, y, 0.012), (xc, y, 0.03), CHROME, 8)
        cube((xc - 0.025, -0.70, 0.08), (xc + 0.025, -0.65, 0.82), FRAME, 0.004)          # front leg
        cube((xc - 0.025, -0.05, 0.08), (xc + 0.025, 0.0, 1.40), FRAME, 0.004)            # back upright
        cube((xc - 0.025, -0.70, 0.78), (xc + 0.025, -0.05, 0.82), FRAME, 0.004)          # top rail
        xprism([(-0.05, 1.28), (-0.30, 1.28), (-0.05, 1.12)], xc - 0.005, xc + 0.005, FRAME, 0.002)  # shelf gusset
        for z in (0.35, 0.55, 1.0, 1.1, 1.2):                                              # upright slots
            cube((xc - 0.004, -0.0506, z), (xc + 0.004, -0.05, z + 0.03), RUB)
    cube((-0.83, -0.045, 0.25), (0.83, -0.005, 0.29), FRAME, 0.003)                       # rear and front rails
    cube((-0.83, -0.70, 0.78), (0.83, -0.66, 0.82), FRAME, 0.003)
    cube((-0.83, -0.045, 1.35), (0.83, -0.005, 1.40), FRAME, 0.003)                       # top beam
    cube((-0.90, -0.76, 0.82), (0.90, -0.05, 0.85), TOP, 0.003)                           # worktop
    zprism(rrect(-0.86, 0.86, -0.74, -0.08, 0.012, 3), 0.85, 0.852, MATm, 0.0006)          # ESD mat
    cyl(0.006, (0.82, -0.72, 0.852), (0.82, -0.72, 0.857), CHROME, 12)                    # its earth stud and cord
    pipe([(0.82, -0.72, 0.856), (0.835, -0.745, 0.855), (0.845, -0.756, 0.845), (0.85, -0.757, 0.80), (0.855, -0.705, 0.76)],
         0.002, mat("Earth", lin(0.2, 0.6, 0.25), 0.5), 0.01, sides=6)
    cube((0.84, -0.712, 0.73), (0.87, -0.70, 0.77), RUB, 0.003)
    cube((-0.83, -0.33, 1.28), (0.83, -0.05, 1.30), FRAME, 0.003)                         # shelf and its lip
    cube((-0.83, -0.335, 1.255), (0.83, -0.325, 1.30), FRAME, 0.002)
    cube((-0.45, -0.325, 1.19), (0.45, -0.27, 1.255), STRIP, 0.004)                       # socket strip
    for i in range(6):
        x = -0.375 + 0.15 * i
        cube((x - 0.045, -0.3275, 1.198), (x + 0.045, -0.325, 1.247), SOCK, 0.002)
        cube((x - 0.0015, -0.328, 1.225), (x + 0.0015, -0.3275, 1.237), RUB)
        for dx in (-0.011, 0.011):
            cube((x + dx - 0.004, -0.328, 1.207), (x + dx + 0.004, -0.3275, 1.212), RUB)
        cube((x + 0.026, -0.33, 1.222), (x + 0.036, -0.3275, 1.238), mat("Switch", lin(0.85, 0.15, 0.1), 0.4)
             if i == 0 else bpy.data.materials["Switch"], 0.001)
    k = len(made)                                                                         # the oscilloscope
    cube((-0.18, -0.065, 0.012), (0.18, 0.065, 0.18), SCOPE, 0.01)
    cube((-0.175, -0.068, 0.018), (0.175, -0.064, 0.174), RUB, 0.003)
    cube((-0.168, -0.0685, 0.055), (0.025, -0.0675, 0.168), SCOPE, 0.002)                  # screen surround
    screen_front(-0.163, 0.02, 0.06, 0.163, -0.0688, DISP)
    pipe([(-0.158 + 0.175 * t / 40, -0.069, 0.112 + 0.03 * sin(2 * pi * 2.5 * t / 40)) for t in range(41)], 0.0008, TRACE, sides=4)
    for j, (x, z, r) in enumerate(((0.06, 0.14, 0.013), (0.105, 0.14, 0.013), (0.15, 0.14, 0.013),
                                   (0.06, 0.095, 0.01), (0.105, 0.095, 0.01), (0.15, 0.095, 0.01))):
        cyl(r, (x, -0.068, z), (x, -0.08, z), SCOPE, 20, 0.002)
    for c in range(4):
        for r in range(2):
            cube((0.045 + c * 0.033, -0.071, 0.158 + r * 0.0), (0.067 + c * 0.033, -0.068, 0.166), SCOPE, 0.001) if r == 0 else None
    for c in range(4):
        x = 0.05 + c * 0.035
        cyl(0.0075, (x, -0.068, 0.04), (x, -0.08, 0.04), CHROME, 12, 0.001)                # BNC inputs
        cyl(0.0035, (x, -0.08, 0.04), (x, -0.0805, 0.04), RUB, 8)
    for x in (-0.15, 0.15):
        for y in (-0.05, 0.05):
            cyl(0.012, (x, y, 0.0), (x, y, 0.012), RUB, 12, 0.002)
    pipe([(-0.12, 0.0, 0.18), (-0.12, 0.0, 0.195), (0.12, 0.0, 0.195), (0.12, 0.0, 0.18)], 0.006, SCOPE, 0.01)   # handle
    pipe([(0.05, -0.08, 0.04), (0.05, -0.11, 0.03), (0.07, -0.16, 0.004), (0.16, -0.2, 0.004), (0.26, -0.17, 0.004),
          (0.30, -0.13, 0.004)], 0.0022, RUB, 0.03, sides=6)                                 # the probe lead
    cyl(0.006, (0.30, -0.13, 0.006), (0.34, -0.10, 0.006), RUB, 12, 0.001)
    cyl(0.0015, (0.34, -0.10, 0.006), (0.36, -0.085, 0.006), CHROME, 6)
    place(since(k), (-0.25, -0.40, 0.852))
    save("lsw_esd_bench", 1.80, 0.76, 1.40)


def handrail():
    """Wall handrail: a round timber rail with domed ends on three satin-steel brackets (round wall rose, cranked arm,
    saddle under the rail)."""
    RAIL, BRACKET = mat("Rail", lin(0.55, 0.36, 0.2), 0.45), steel("Bracket", (0.72, 0.73, 0.74), 0.3)
    yc, zc, r = -0.0575, 0.0775, 0.0225
    cyl(r, (-0.9775, yc, zc), (0.9775, yc, zc), RAIL, 32)
    for s in (-1, 1):
        o = ball(r, (s * 0.9775, yc, zc), RAIL, 32)
    for x in (-0.85, 0.0, 0.85):
        cyl(0.03, (x, 0.0, 0.03), (x, -0.006, 0.03), BRACKET, 32, 0.0015)                   # wall rose
        pipe([(x, -0.006, 0.03), (x, -0.032, 0.03), (x, yc, 0.048)], 0.0055, BRACKET, 0.012, sides=12)
        cube((x - 0.022, yc - 0.007, zc - r - 0.005), (x + 0.022, yc + 0.007, zc - r + 0.004), BRACKET, 0.002)  # saddle
    save("lsw_handrail", 2.00, 0.08, 0.10)


def booking_panel():
    """Meeting-room booking panel: a slim graphite housing on its wall plate, black glass front with the screen,
    status light bars down both sides, the proximity sensor."""
    BODY, SCREEN = mat("Body", lin(0.12, 0.12, 0.13), 0.4), mat("Screen", lin(0.03, 0.05, 0.06), 0.15)
    BEZEL, LED = mat("Bezel", lin(0.02, 0.02, 0.025), 0.12), mat("Led", lin(0.2, 1.0, 0.4), 0.4, 0, 3.0)
    cube((-0.07, -0.008, 0.03), (0.07, 0.0, 0.11), BODY, 0.002)
    cube((-0.10, -0.028, 0.0), (0.10, -0.006, 0.14), BODY, 0.005)
    cube((-0.097, -0.0295, 0.003), (0.097, -0.027, 0.137), BEZEL, 0.0015)
    screen_front(-0.088, 0.088, 0.017, 0.123, -0.0298, SCREEN)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.0996, s * 0.1003))
        cube((x0, -0.024, 0.02), (x1, -0.01, 0.12), LED)
    cyl(0.002, (0, -0.0295, 0.13), (0, -0.0298, 0.13), BODY, 12)
    save("lsw_booking_panel", 0.20, 0.03, 0.14)


def charge_dock():
    """Robot charging dock on the floor: a moulded white back with a concave face and a seam, a low ramped plate in
    front with a curved lip, two spring-loaded copper contacts on their springs in a dark recess, a status LED, vents."""
    BODY, CONTACT, LED = mat("Body", lin(0.92, 0.92, 0.92), 0.35), mat("Contact", lin(0.85, 0.55, 0.3), 0.3, 0.35), \
        mat("Led", lin(0.2, 0.6, 1.0), 0.4, 0, 4.0)
    RUB = rubber()
    face = lambda x: -0.14 - 0.10 * (x / 0.57) ** 2                                   # the concave face, in plan
    xs = [0.57 * k / 12 for k in range(-12, 13)]
    out = [(0.57, 0.0), (-0.57, 0.0)] + [(x, face(x)) for x in xs]
    bev(zprism(out, 0.0, 0.40, BODY), 0.02)
    ribbon([(x, face(x) - 0.0008, 0.06) for x in xs[1:-1]], (0, 0, 0.003), RUB, 0.0012)  # mould seam
    xr = [0.13 * k / 6 for k in range(-6, 7)]
    ribbon([(x, face(x) - 0.002, 0.07) for x in xr], (0, 0, 0.10), RUB, 0.002)           # the dark contact window
    lip = lambda x: -0.31 - 0.10 * (1 - (x / 0.5) ** 2)
    xl = [0.5 * k / 12 for k in range(-12, 13)]
    o = zprism([(0.5, -0.12), (-0.5, -0.12)] + [(x, lip(x)) for x in xl], 0.0, 0.025, BODY)   # the ramped plate
    for v in o.data.vertices:
        if v.co.z > 0.001:
            t = min(max((v.co.y - lip(v.co.x)) / 0.18, 0.0), 1.0)
            v.co.z = 0.008 + 0.017 * t
    bev(o, 0.006)
    for x in (-0.25, 0.25):                                                              # wheel tracks
        cube((x - 0.04, -0.30, 0.012), (x + 0.04, -0.16, 0.026), RUB, 0.003)
    for x in (-0.06, 0.06):                                                              # the contacts on springs
        cube((x - 0.035, -0.172, 0.10), (x + 0.035, -0.16, 0.14), CONTACT, 0.004)
        for dx in (-0.02, 0.02):
            pipe(helix((x + dx, 0, 0.12), 0.007, -0.143, -0.16, 4, axis="y", n=10), 0.0012, CONTACT, sides=6)
    cyl(0.006, (0, -0.139, 0.33), (0, -0.1425, 0.33), LED, 16)
    for i in range(8):
        x = -0.21 + 0.06 * i
        cube((x - 0.02, -0.09, 0.3995), (x + 0.02, -0.04, 0.4), RUB)
    save("lsw_charge_dock", 1.14, 0.41, 0.40)


def coffee_machine():
    """Office bean-to-cup coffee machine: silver body, black control panel with lit keys, the dispensing head with two
    spouts in a dark recess, a drip tray with its grille and float, a white cup of coffee under the spout, the bean
    hopper lid and a cup-warmer plate on top."""
    BODY, PANEL, CUP = mat("Body", lin(0.62, 0.63, 0.65), 0.35, 0.2), mat("Panel", lin(0.04, 0.04, 0.045), 0.15), \
        mat("Cup", lin(0.95, 0.95, 0.93), 0.25)
    RUB, CHROME = rubber(), steel("Chrome", (0.8, 0.81, 0.83), 0.25)
    ICON, COFFEE = mat("Icon", lin(0.9, 0.92, 1.0), 0.4, 0, 2.0), mat("Coffee", lin(0.22, 0.12, 0.06), 0.2)
    o = cube((-0.15, -0.38, 0.0), (0.15, 0.0, 0.398), BODY)
    cutbox(o, (-0.085, -0.45, 0.035), (0.085, -0.25, 0.27), RUB)                         # the recess
    bev(o, 0.012)
    cube((-0.135, -0.386, 0.285), (0.135, -0.378, 0.385), PANEL, 0.004)                   # control panel
    for i in range(5):
        cyl(0.0085, (-0.1 + 0.05 * i, -0.386, 0.31), (-0.1 + 0.05 * i, -0.3875, 0.31), ICON, 16)
    cube((-0.05, -0.3865, 0.335), (0.05, -0.386, 0.37), mat("Display", lin(0.1, 0.12, 0.14), 0.2, 0, 0.8))
    cube((-0.035, -0.37, 0.215), (0.035, -0.30, 0.27), CHROME, 0.006)                     # dispensing head
    for x in (-0.012, 0.012):
        cyl(0.006, (x, -0.345, 0.215), (x, -0.345, 0.20), CHROME, 12, 0.001)
    cube((-0.10, -0.40, 0.0), (0.10, -0.25, 0.035), BODY, 0.004)                          # drip tray and grille
    cube((-0.092, -0.395, 0.035), (0.092, -0.26, 0.038), CHROME, 0.001)
    for i in range(7):
        cube((-0.08, -0.385 + i * 0.018, 0.0379), (0.08, -0.379 + i * 0.018, 0.0384), RUB)
    cyl(0.006, (0.075, -0.40, 0.02), (0.075, -0.4005, 0.02), mat("Float", lin(0.85, 0.15, 0.1), 0.4), 12)
    cup = (0, -0.33, 0.038)                                                               # the cup of coffee
    lathe([(0, 0.0), (0.026, 0.0), (0.03, 0.004), (0.036, 0.03), (0.04, 0.072), (0.0405, 0.076), (0.037, 0.076),
           (0.033, 0.035), (0.026, 0.012), (0, 0.012)], CUP, cup, 32)
    lathe([(0, 0.062), (0.0352, 0.062)], COFFEE, cup, 32)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.017, minor_radius=0.0045, major_segments=20, minor_segments=8,
                                     location=(0.046, -0.33, 0.038 + 0.045), rotation=(radians(90), 0, 0))
    active(CUP)
    cube((-0.13, -0.24, 0.398), (0.02, -0.03, 0.40), PANEL, 0.001)                        # bean hopper lid
    cube((0.035, -0.30, 0.398), (0.13, -0.03, 0.40), CHROME, 0.001)                       # cup warmer
    save("lsw_coffee_machine", 0.30, 0.40, 0.40)


MODELS = [med_lockers, drawer_bank, oxygen, squad_bench, defib, crash_cart, supply_cabinet,
          ventilator, bed_pendant, radio_charger, water_dispenser, pamphlet_rack, microwave, forklift,
          pallet, roller_shutter, longspan, crac, suppression, guestbook_stand, floor_lamp,
          bp_kiosk, mesh_fence, esd_bench, handrail, booking_panel, charge_dock, coffee_machine]


if __name__ == "__main__":
    for fn in MODELS:
        if ONLY is None or fn.__name__ in ONLY:
            reset()
            fn()
