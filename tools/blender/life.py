"""Moving things in an HDB estate at night: a feral rock pigeon and a common myna (the game hops and pecks them), a
T-shirt on a plastic hanger, a bath towel folded over a bar and a red getai / funeral banner on its rod (the game rocks
these about their hanging point), and a sodium street-lamp head. Metres.
Birds: standing, head to +X, feet on z = 0, centred on x and y. Hung things: origin at the hanging point, the top
centre, so they span z in [-H, 0], centred on x and y. Lamp head: the bottom of its glass bowl on z = 0, centred on x
and y. The game stretches each model to its prop box and recolours the named material slots, so the boxes below are
the contract: each model is built near its box and then fitted to it exactly (save() prints how far off it was).
One glTF per model in OUT_DIR/lsw_<name>/.
Run: blender -b --factory-startup --python tools/blender/life.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os
import numpy as np
from math import radians, sin, cos, pi, sqrt, atan2, exp
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, export, made

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
ONLY = set(ARGS[1].split(",")) if len(ARGS) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
MODELS = {}


def model(lo, hi):
    """Register a model and the box it must fill."""
    def reg(f):
        MODELS["lsw_" + f.__name__] = (f, np.array(lo, float), np.array(hi, float))
        return f
    return reg


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ramp(d, lam):
    """0 at a seam, rising like a rolled edge (a quarter circle) to 1 at lam from it."""
    t = np.minimum(np.asarray(d) / lam, 1.0)
    return np.sqrt(1 - (1 - t) ** 2)


def seg_dist(P, segs):
    """Distance from each 2D point in P (N, 2) to the nearest of segs (M, 2, 2)."""
    P, S = np.asarray(P, float).reshape(-1, 2), np.asarray(segs, float)
    A, AB = S[:, 0], S[:, 1] - S[:, 0]
    AP = P[:, None, :] - A[None]
    t = np.clip((AP * AB).sum(-1) / (AB * AB).sum(-1), 0, 1)
    D = AP - t[..., None] * AB
    return np.sqrt((D * D).sum(-1)).min(1)


def polyline(pts):
    return [(a, b) for a, b in zip(pts, pts[1:])]


def obj(bm, name="p"):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def convert(o):
    """A metaball or curve made into a mesh in place; returns the mesh object."""
    for x in bpy.context.scene.objects:
        x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    return bpy.context.view_layer.objects.active


def grid(bm, P, want):
    """Quads over P (rows, cols, 3) into bm, wound so their normals face along want (the outside)."""
    V = [[bm.verts.new(tuple(p)) for p in row] for row in P]
    fs = [bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
          for j in range(len(V) - 1) for i in range(len(V[0]) - 1)]
    fs[0].normal_update()
    if fs[0].normal.dot(Vector(want)) < 0:
        bmesh.ops.reverse_faces(bm, faces=fs)
    return V


def cloth(bm, m, thick, offset=-1.0):
    """The sheets in bm as one cloth object, thickened inward (offset -1) or about the middle (0)."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    o = keep(obj(bm, "cloth"), m)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = thick, offset
    return o


def tube(pts, r, m, res=2):
    """A round tube of radius r along the points, its ends capped."""
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, res, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    o = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(o)
    return keep(convert(o), m)


def rod(a, b, r1, r2, m, verts=12):
    """A cone frustum from point a (radius r1) to b (radius r2)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length, location=(a + b) / 2,
                                    rotation=d.to_track_quat("Z", "Y").to_euler())
    return active(m)


def ball(c, r, m, scale=(1, 1, 1), rot=(0, 0, 0), segs=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=c,
                                         rotation=[radians(a) for a in rot])
    o = active(m)
    o.scale = scale
    return o


def lathe(prof, m, segs=64):
    """A solid of revolution about z from (r, z) points, the axis ends welded."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * pi, steps=segs, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return keep(obj(bm, "lathe"), m)


def paint(o, slots, pick):
    """Several slots on one part: pick(face centre) -> index into slots."""
    o.data.materials.clear()
    for m in slots:
        o.data.materials.append(m)
    for p in o.data.polygons:
        p.material_index = pick(p.center)


def bisect(o, planes):
    """Cut o along planes (point, normal) so colour borders that follow them come out crisp."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    bm.to_mesh(o.data)
    bm.free()


def save(name, lo, hi):
    """Apply modifiers and transforms, fit the whole model to its box, export, print the check line."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    cos_ = []
    for o in made:
        c = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", c)
        cos_.append(c.reshape(-1, 3))
    allc = np.concatenate(cos_)
    mn, mx = allc.min(0), allc.max(0)
    k = (hi - lo) / (mx - mn)
    print(f"FIT {name} built {np.round(mx - mn, 4)} from {np.round(mn, 4)} scaled {np.round(k, 3)}")
    for o, c in zip(made, cos_):
        o.data.vertices.foreach_set("co", (lo + (c - mn) * k).ravel())
        o.data.update()
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    o = bpy.context.view_layer.objects.active
    co = np.array([v.co for v in o.data.vertices])
    a, b = co.min(0), co.max(0)
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(f"CHECK {name} W {b[0] - a[0]:.4f} D {b[1] - a[1]:.4f} H {b[2] - a[2]:.4f} x {a[0]:.4f}..{b[0]:.4f} "
          f"y {a[1]:.4f}..{b[1]:.4f} z {a[2]:.4f}..{b[2]:.4f} tris {tris} slots {[m.name for m in o.data.materials]}")


# ---------------------------------------------------------------- birds
K = sqrt(1 - (0.6 / 4.0) ** (1 / 3))   # how much of a metaball element shows on its own (stiffness 4, threshold 0.6)


def blob(elems, res=0.0036):
    """One smooth mass from overlapping ellipsoids (centre, semi-axes, pitch about y in degrees). Metaballs tessellate
    no finer than 5 mm, so it is built at 10x and shrunk."""
    S = 10.0
    mb = bpy.data.metaballs.new("mb")
    mb.resolution = mb.render_resolution = res * S
    mb.threshold = 0.6
    o = bpy.data.objects.new("mb", mb)
    bpy.context.collection.objects.link(o)
    for c, ax, pitch in elems:
        e = mb.elements.new(type="ELLIPSOID")
        e.co, e.radius, e.stiffness = [v * S for v in c], 1.0, 4.0
        e.size_x, e.size_y, e.size_z = [a * S / K for a in ax]
        e.rotation = Euler((0, radians(pitch), 0)).to_quaternion()
    o = convert(o)
    o.scale = (1 / S,) * 3
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return keep(o, None)


def loft(rings):
    """A closed tube through rings of points (all the same count), each end shut with a fan."""
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(V[0])
    for a, b in zip(V, V[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for r in (V[0], V[-1]):
        c = bm.verts.new(sum((v.co for v in r), Vector()) / n)
        for i in range(n):
            bm.faces.new((r[i], r[(i + 1) % n], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return keep(obj(bm, "loft"), None)


def wing(side, x0, x1, z0, z1, y0, y1, H, T, roll, bulge=0.0, n=34, m=20):
    """A folded wing on the body's flank, shoulder at x0 to tip at x1: an outline round at the shoulder and pointed at
    the tip, its top edge leaning in over the back by roll degrees."""
    rings = []
    for k in range(n + 1):
        q = 0.004 + 0.992 * k / n
        x, zc = x0 + (x1 - x0) * q, z0 + (z1 - z0) * q
        yc = side * (y0 + (y1 - y0) * q * q + bulge * sin(pi * q))
        h = H * sin(pi * q) ** 0.55 * (1 - 0.55 * q) + 0.0012
        t = T * sin(pi * q) ** 0.5 * (1 - 0.5 * q) + 0.0008
        ro = radians(roll * (1 - 0.4 * q))
        ring = []
        for i in range(m):
            a = 2 * pi * i / m
            nn, uu = t * cos(a), h * sin(a)
            ring.append((x, yc + side * (nn * cos(ro) - uu * sin(ro)), zc + nn * sin(ro) + uu * cos(ro)))
        rings.append(ring)
    return loft(rings)


def tail(x0, x1, z0, z1, w0, w1, t0, t1, n=24, m=24):
    """A closed, folded tail from the rump (x0) back to its tip (x1): flat, a little wider at the end, its tip rounded."""
    rings = []
    for k in range(n + 1):
        q = k / n
        x, zc = x0 + (x1 - x0) * q, z0 + (z1 - z0) * q
        w = (w0 + (w1 - w0) * q) * (sqrt(max(0.0, 1 - ((q - 0.82) / 0.18) ** 2)) if q > 0.82 else 1.0) + 0.0015
        t = t0 + (t1 - t0) * q
        ring = []
        for i in range(m):
            a = 2 * pi * i / m
            c, s = cos(a), sin(a)
            ring.append((x, w * np.sign(c) * abs(c) ** 0.6, zc + t * np.sign(s) * abs(s) ** 0.8))
        rings.append(ring)
    return loft(rings)


def leg(hip, ankle, r, m, claw, toe_r=0.0026, toes=((-24, 0.029), (0, 0.034), (24, 0.029), (180, 0.019)), splay=0):
    """Bare tarsus from the belly feathers to the ankle, three toes forward and one back flat on the ground, claws."""
    rod(hip, ankle, r, r * 0.85, m)
    ax, ay, zt = ankle[0], ankle[1], toe_r
    ball((ax, ay, toe_r * 1.35), toe_r * 1.35, m)
    for yaw, L in toes:
        a = radians(yaw + splay)
        d = Vector((cos(a), sin(a), 0))
        root = Vector((ax, ay, zt))
        tip = root + d * L
        rod(root, tip, toe_r, toe_r * 0.6, m, 10)
        rod(tip, tip + d * 0.0055 + Vector((0, 0, -0.0012)), toe_r * 0.6, 0.0003, claw, 8)


def eye(c, side, r, iris, pupil, out=(0.25, 1, 0.15)):
    """An eye bead set into the head, its pupil on the outward face."""
    o = Vector((out[0], side * out[1], out[2])).normalized()
    ball(c, r, iris, segs=12, rings=8)
    ball(Vector(c) + o * r * 0.62, r * 0.55, pupil, segs=10, rings=6)


@model((-0.15, -0.06, 0.0), (0.15, 0.06, 0.24))
def pigeon():
    """Feral rock pigeon: pale blue-grey body and wings with two black bars, slate head, an iridescent green and purple
    neck, black-banded tail, dark beak with its whitish cere, orange eye, coral feet."""
    FEATHER = mat("Feather", lin(0.62, 0.65, 0.70), 0.85)
    NECK = mat("Neck", lin(0.22, 0.45, 0.36), 0.35, 0.3)
    SHEEN = mat("Sheen", lin(0.42, 0.26, 0.46), 0.35, 0.3)
    SLATE = mat("Slate", lin(0.38, 0.41, 0.48), 0.8)
    DARK = mat("Dark", lin(0.11, 0.11, 0.13), 0.75)
    BEAK = mat("Beak", lin(0.17, 0.16, 0.17), 0.4)
    LEG = mat("Leg", lin(0.80, 0.38, 0.40), 0.5)
    EYE = mat("Eye", lin(0.90, 0.45, 0.10), 0.2)
    HEAD, BASE = Vector((0.086, 0, 0.212)), Vector((0.045, 0, 0.14))   # head centre, neck base: the neck axis

    body = blob([((-0.005, 0, 0.098), (0.088, 0.058, 0.050), -16),    # body, tail end low
                 ((0.040, 0, 0.115), (0.050, 0.054, 0.050), 0),      # the plump breast
                 ((0.000, 0, 0.076), (0.060, 0.047, 0.034), -10),    # belly
                 ((0.064, 0, 0.162), (0.029, 0.029, 0.042), 22),     # neck, leaning forward
                 ((0.086, 0, 0.212), (0.026, 0.023, 0.024), 0),      # head
                 ((-0.066, 0, 0.088), (0.040, 0.033, 0.027), -18)])  # rump into the tail

    ax = HEAD - BASE                                     # s = p.g + s0: up the neck, the bands lower at the breast
    g = ax / ax.length_squared + Vector((0.18 / 0.05, 0, 0))
    s0 = -BASE.dot(ax) / ax.length_squared - 0.18 * 0.06 / 0.05
    br = Vector((1, 0, 0.5))                             # the slate breast: p.br > 0.10
    bisect(body, [(g * ((k - s0) / g.length_squared), g) for k in (0.78, 0.42, 0.12)] +
           [((-0.02, 0, 0), (1, 0, 0)), (br * (0.10 / br.length_squared), br)])

    def body_slot(c):
        s = c.dot(g) + s0
        if s > 0.78:
            return 3                                     # slate head
        if s > 0.42:
            return 1                                     # green upper neck
        if s > 0.12 and c.x > -0.02:
            return 2                                     # purple lower neck
        return 3 if c.dot(br) > 0.10 else 0              # slate breast, pale grey belly and back
    paint(body, (FEATHER, NECK, SHEEN, SLATE), body_slot)

    # folded wings: two black bars across the secondaries, the primaries' tips dark
    X0, X1, Z0, Z1 = 0.050, -0.128, 0.144, 0.084
    ax = Vector((X1 - X0, 0, Z1 - Z0)).normalized()
    n = Vector((-cos(radians(30)), 0, -sin(radians(30))))   # the bars lean back at the top
    P = lambda q: Vector((X0 + (X1 - X0) * q, 0, Z0 + (Z1 - Z0) * q))
    bands = [(P(0.49).dot(n), P(0.545).dot(n)), (P(0.615).dot(n), P(0.67).dot(n)), (P(0.80).dot(n), 9.0)]
    for side in (-1, 1):
        w = wing(side, X0, X1, Z0, Z1, 0.042, 0.027, 0.040, 0.0075, 24, 0.004)
        bisect(w, [(n * s, n) for b in bands for s in b if s < 9])
        paint(w, (FEATHER, DARK), lambda c: int(any(a <= c.dot(n) <= b for a, b in bands)))

    t = tail(-0.055, -0.166, 0.094, 0.059, 0.021, 0.031, 0.0085, 0.0035)
    bisect(t, [((-0.141, 0, 0), (1, 0, 0))])
    paint(t, (FEATHER, DARK), lambda c: int(c.x < -0.141))

    # beak, slightly down-curved, the cere over its base, eyes
    rod((0.103, 0, 0.207), (0.117, 0, 0.2045), 0.0047, 0.0031, BEAK).scale.x = 0.8
    rod((0.117, 0, 0.2045), (0.128, 0, 0.2005), 0.0031, 0.0007, BEAK).scale.x = 0.8
    ball((0.1065, 0, 0.2108), 0.0062, FEATHER, scale=(1, 0.62, 0.55))
    for side in (-1, 1):
        eye((0.093, side * 0.0175, 0.2175), side, 0.0046, EYE, DARK)
        leg((0.012, side * 0.019, 0.058), (0.019, side * 0.021, 0.006), 0.0032, LEG, DARK, splay=side * 8)


@model((-0.13, -0.05, 0.0), (0.13, 0.05, 0.20))
def myna():
    """Common myna: brown body, glossy black hood, the bare yellow skin behind the eye, yellow beak and legs, white
    wing patch at the base of the black primaries, white under the tail and on the tail's tip."""
    BODY = mat("Body", lin(0.42, 0.28, 0.18), 0.8)
    HEADM = mat("Head", lin(0.05, 0.05, 0.055), 0.45)
    YEL = mat("Yellow", lin(0.95, 0.76, 0.10), 0.45)
    WHITE = mat("White", lin(0.92, 0.92, 0.90), 0.7)
    HEAD = Vector((0.056, 0, 0.176))

    body = blob([((-0.012, 0, 0.095), (0.070, 0.049, 0.044), -26),
                 ((0.024, 0, 0.108), (0.040, 0.046, 0.044), 0),
                 ((-0.004, 0, 0.074), (0.050, 0.043, 0.031), -18),
                 ((0.040, 0, 0.145), (0.025, 0.026, 0.034), 16),
                 ((0.056, 0, 0.176), (0.025, 0.022, 0.0225), 0),
                 ((0.069, 0, 0.182), (0.014, 0.013, 0.012), 0),       # the steep forehead
                 ((-0.064, 0, 0.083), (0.035, 0.029, 0.024), -28)])

    hood = Vector((0.45, 0, 1))                          # the black hood: p.hood > 0.1315, down onto the breast
    bisect(body, [(hood * (0.1315 / hood.length_squared), hood), ((-0.05, 0, 0), (1, 0, 0)), ((0, 0, 0.075), (0, 0, 1)),
                  ((0, 0.022, 0), (0, 1, 0)), ((0, -0.022, 0), (0, 1, 0))])

    def body_slot(c):
        if c.dot(hood) > 0.1315:
            return 1
        if c.x < -0.05 and c.z < 0.075 and abs(c.y) < 0.022:
            return 3                                     # white under the tail
        return 0
    paint(body, (BODY, HEADM, YEL, WHITE), body_slot)

    X0, X1, Z0, Z1 = 0.036, -0.108, 0.130, 0.076
    for side in (-1, 1):
        w = wing(side, X0, X1, Z0, Z1, 0.036, 0.023, 0.033, 0.0065, 24, 0.004)
        low = Vector((-(Z1 - Z0) / (X1 - X0), 0, 1))     # below the wing's axis by 3 mm
        bisect(w, [((X0 + (X1 - X0) * q, 0, 0), (1, 0, 0)) for q in (0.58, 0.66, 0.68)] +
               [(low * ((Z0 - 0.003 + low.x * X0) / low.length_squared), low)])

        def wing_slot(c):
            q = (c.x - X0) / (X1 - X0)
            if 0.58 <= q <= 0.66 and c.dot(low) < Z0 - 0.003 + low.x * X0:
                return 2                                 # the white patch at the primaries' base
            return 1 if q > 0.68 else 0
        paint(w, (BODY, HEADM, WHITE), wing_slot)

    t = tail(-0.058, -0.157, 0.082, 0.044, 0.016, 0.023, 0.0075, 0.003)
    bisect(t, [((-0.146, 0, 0), (1, 0, 0))])
    paint(t, (HEADM, WHITE), lambda c: int(c.x < -0.146))

    rod((0.072, 0, 0.172), (0.088, 0, 0.169), 0.0058, 0.0040, YEL).scale.x = 0.75
    rod((0.088, 0, 0.169), (0.101, 0, 0.1625), 0.0040, 0.0008, YEL).scale.x = 0.75
    for side in (-1, 1):
        ball((0.0565, side * 0.0185, 0.1772), 0.01, YEL, scale=(1.1, 0.45, 0.75), rot=(0, -15, 0))   # bare skin patch
        eye((0.0605, side * 0.0205, 0.179), side, 0.0034, HEADM, HEADM)
        leg((0.006, side * 0.016, 0.06), (0.012, side * 0.017, 0.006), 0.003, YEL, HEADM, toe_r=0.0023,
            toes=((-22, 0.026), (0, 0.030), (22, 0.026), (180, 0.018)), splay=side * 8)


# ---------------------------------------------------------------- hung things
@model((-0.25, -0.03, -0.75), (0.25, 0.03, 0.0))
def shirt_hung():
    """A cotton T-shirt on a plastic hanger: front and back layers seamed at the sides and shoulders, open at the hem
    and the crew neck (lower in front), sleeves dropping over the body's sides, drape folds below the shoulders; the
    hanger's hook, its boss in the neck opening and its arms under the shoulder seams. Hook top at z = 0."""
    CLOTH = mat("Cloth", lin(0.87, 0.87, 0.85), 0.9)
    HANG = mat("Hanger", lin(0.20, 0.46, 0.78), 0.4)
    ZH, XN, ZN, SLOPE = -0.75, 0.075, -0.095, 0.5      # hem; where neckline meets the shoulder seam; shoulder fall
    XS = 0.194
    ZS = ZN - (XS - XN) * SLOPE                         # the shoulder point
    TM, LAM, TS, LS = 0.014, 0.035, 0.009, 0.028        # body / sleeve half-gap and how fast it opens from a seam

    def ztop(x, dip):
        ax = abs(x)
        return ZN - (ax - XN) * SLOPE if ax >= XN else ZN - dip * (1 - (ax / XN) ** 2) ** 0.6

    def X(z):
        return 0.2 if z < -0.33 else 0.2 - 0.006 * (z + 0.33) / (ZS + 0.33)

    closed = [seg for s in (-1, 1) for seg in polyline([(s * X(z), z) for z in np.linspace(ZH, ZS, 40)])]
    closed += [seg for s in (-1, 1) for seg in polyline([(s * x, ZN - (x - XN) * SLOPE) for x in np.linspace(XS, XN, 10)])]

    def tbody(x, z):
        """Half the gap between the body's layers at (x, z); 0 off the body."""
        x, z = np.asarray(x, float), np.asarray(z, float)
        inside = (np.abs(x) <= np.vectorize(X)(z)) & (z >= ZH - 0.02) & (z <= np.vectorize(lambda a: ztop(a, 0))(x))
        return np.where(inside, TM * ramp(seg_dist(np.stack([x, z], -1), closed), LAM).reshape(x.shape), 0.0)

    sm = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1))

    def crease(x, z):
        """How far the whole shirt is pushed back (+y) at (x, z): long sways both layers share."""
        return (0.004 * np.sin(2 * pi * x / 0.17 + 0.6) * sm((-0.2 - z) / 0.35) +
                0.002 * np.sin(2 * pi * x / 0.085 + 2.1 + 5 * z) * sm((-0.45 - z) / 0.3))

    # drape folds, (from, to, height, half-width) in x, z; each layer its own, mirrored left and right
    FOLDS = {True: [((0.17, -0.19), (0.09, -0.40), 0.0045, 0.013), ((0.13, -0.30), (0.145, -0.73), 0.0035, 0.016),
                    ((0.07, -0.47), (0.08, -0.74), -0.002, 0.012), ((0.035, -0.19), (0.0, -0.215), 0.003, 0.016),
                    ((0.2, -0.43), (0.0, -0.43), 0.0016, 0.009)],
             False: [((0.17, -0.19), (0.10, -0.38), 0.004, 0.014), ((0.08, -0.35), (0.06, -0.73), 0.003, 0.017)]}
    FOLDS = {k: [((s * a[0], a[1]), (s * b[0], b[1]), h, w) for a, b, h, w in v for s in (-1, 1)] for k, v in FOLDS.items()}
    FOLDS[True].append(((0.01, -0.42), (0.03, -0.74), 0.003, 0.018))

    def bodyoff(x, z, front):
        """How far a body layer stands off the shirt's middle at (x, z): the gap, puffed and folded; 0 at the seams."""
        x, z = np.asarray(x, float), np.asarray(z, float)
        if front:
            p = 1 + 0.18 * np.sin(2 * pi * x / 0.23 + 1.3) * np.sin(2 * pi * z / 0.31 + 0.4)
        else:
            p = 1 + 0.15 * np.sin(2 * pi * x / 0.19 + 0.2) * np.sin(2 * pi * z / 0.27 + 2.0)
        P2 = np.stack([x, z], -1).reshape(-1, 2)
        for a, b, h, w in FOLDS[front]:
            p = p + (h / TM) * np.exp(-(seg_dist(P2, [(a, b)]) / w) ** 2).reshape(x.shape)
        return tbody(x, z) * p

    # the body: front and back sheets, welded where they meet along the side and shoulder seams
    NU, NV = 40, 56
    bm = bmesh.new()
    edges = {}
    for front, dip in ((True, 0.065), (False, 0.015)):
        XZ = np.zeros((NV + 1, NU + 1, 2))
        for j in range(NV + 1):
            v = j / NV
            for i in range(NU + 1):
                u = -1 + 2 * i / NU
                x = u * 0.2
                z = ZH + v * (ztop(x, dip) - ZH)
                x = u * X(z)
                z = ZH + v * (ztop(x, dip) - ZH)
                z += 0.006 * sin(2 * pi * x / 0.14 + (1.0 if front else 2.2)) * (1 - u * u) * (1 - v) ** 6  # the hem's sway
                XZ[j, i] = (x, z)
        x, z = XZ[..., 0], XZ[..., 1] - 1e-9
        P = np.stack([x, crease(x, z) + (-1 if front else 1) * bodyoff(x, z, front), XZ[..., 1]], -1)
        grid(bm, P, (0, -1 if front else 1, 0))
        edges[front] = P
    cloth(bm, CLOTH, 0.0015)

    for front in (True, False):
        P = edges[front]
        tube([tuple(p) for p in P[-1] if abs(p[0]) <= XN + 0.01], 0.0038, CLOTH)   # the collar rib
        tube([tuple(p) for p in P[0]], 0.0019, CLOTH)                              # the hem's turn-up

    # sleeves: flattened tubes seamed to the body along the armhole, dropping over its sides; where a sleeve lies
    # over the body its two layers lie on the body's two faces, so the body passes between them
    NS, NR = 14, 16
    for s in (-1, 1):
        R0, R1 = np.array((s * 0.19, ZS + 0.002)), np.array((s * 0.175, -0.33))
        C1, C2 = np.array((s * 0.25, -0.31)), np.array((s * 0.155, -0.375))
        segs = [(R0, R1), (R0, C1), (R1, C2)]          # armhole, top fold, underarm seam; the cuff is open
        XZ = np.array([[(1 - a) * ((1 - r) * R0 + r * R1) + a * ((1 - r) * C1 + r * C2)
                        for r in np.linspace(0, 1, NR + 1)] for a in np.linspace(0, 1, NS + 1)])
        TSV = TS * ramp(seg_dist(XZ.reshape(-1, 2), segs), LS).reshape(NS + 1, NR + 1)
        FOLD = ramp(seg_dist(XZ.reshape(-1, 2), segs[1:2]), 0.012).reshape(NS + 1, NR + 1)   # 0 on the top fold
        x, z = XZ[..., 0], XZ[..., 1]
        A, Rr = np.meshgrid(np.linspace(0, 1, NS + 1), np.linspace(0, 1, NR + 1), indexing="ij")
        bm = bmesh.new()
        cuff = {}
        for front in (True, False):
            tb = bodyoff(x, z, front)
            near = sm((np.vectorize(X)(z) - np.abs(x)) / 0.008 + 1)    # 1 over the body, 0 from 8 mm past its edge
            off = tb + 0.0035 * near * FOLD + TSV * (1 + 0.25 * np.sin(7 * A + 3 * Rr))
            P = np.stack([x, crease(x, z) + (-1 if front else 1) * off, z], -1)
            grid(bm, P, (0, -1 if front else 1, 0))
            cuff[front] = P[-1]
        cloth(bm, CLOTH, 0.0015)
        for front in (True, False):
            tube([tuple(p) for p in cuff[front]], 0.0018, CLOTH)

    # the hanger: a "?" hook whose top is the hanging point, the boss, two arms inside the shoulders
    RH, RT = 0.021, 0.0035
    ZC = -(RH + RT)
    hook = [(RH * cos(radians(a)), 0, ZC + RH * sin(radians(a))) for a in range(200, -91, -10)]
    tube(hook + [(0, 0, -0.06), (0, 0, -0.086)], RT, HANG, 3)
    cube((-0.016, -0.0055, -0.112), (0.016, 0.0055, -0.082), HANG, 0.004)
    for s in (-1, 1):
        pts = [(s * 0.01, -0.097), (s * 0.075, -0.113), (s * 0.172, -0.161)]
        for (ax_, az), (bx, bz) in zip(pts, pts[1:]):
            L = sqrt((bx - ax_) ** 2 + (bz - az) ** 2)
            o = cube((-0.004, -0.0035, -0.007), (L + 0.004, 0.0035, 0.007), HANG, 0.0025)
            o.rotation_euler = (0, -atan2(bz - az, bx - ax_), 0)
            o.location = (ax_, 0, az)


@model((-0.225, -0.02, -0.60), (0.225, 0.02, 0.0))
def towel_hung():
    """A terry bath towel folded over a bar (the game's), two layers hanging from the fold, the back one a little
    longer, soft folds growing toward the hems, a woven border band above each hem. Fold top at z = 0."""
    CLOTH = mat("Cloth", lin(0.55, 0.69, 0.80), 0.95)
    W, T, RI = 0.45, 0.006, 0.0125                    # width, thickness, the bar's radius inside the fold
    RM = RI + T / 2                                     # the cloth's mid-surface round the bar
    ZC, G0 = -(RM + T / 2), 0.0055                      # the fold's centre; half the gap left at the hems
    rows = []                                           # (y, z, layer: -1 front / +1 back, how far down 0..1)
    for side, zb, n in ((-1, -0.565, 48), (1, -0.597, 50)):
        layer = []
        for k in range(n):
            q = 1 - k / n
            z = ZC + (zb - ZC) * q
            layer.append((side * (G0 + (RM - G0) * 0.5 * (1 + cos(pi * q))), z, side, q, zb))
        if side < 0:
            rows += layer
            rows += [(-RM * cos(f), ZC + RM * sin(f), 0, 0.0, 0.0) for f in np.linspace(0, pi, 16)]
        else:
            rows += list(reversed(layer))
    P = np.zeros((len(rows), 41, 3))
    for j, (y, z, side, q, zb) in enumerate(rows):
        for i, x in enumerate(np.linspace(-W / 2, W / 2, 41)):
            a = 0.0065 * smooth((q - 0.03) / 0.6)
            yy = y + a * (0.65 * sin(2 * pi * x / 0.15 + 0.9 + 1.3 * q) + 0.35 * sin(2 * pi * x / 0.085 + 2.2 + 2.1 * q))
            yy += side * 0.0015 * (a / 0.0065) * sin(2 * pi * x / 0.07 + side * 1.7 + 4 * q)   # and each its own
            if side:
                yy += side * 0.0011 * exp(-(((z - zb) - 0.048) / 0.009) ** 2)        # the woven border band
            zz = z + (0.004 * sin(2 * pi * x / 0.21 + side) * q ** 6 if side else 0.0)  # uneven hems
            P[j, i] = (x, yy, zz)
    bm = bmesh.new()
    grid(bm, P, (0, -1, 0))
    cloth(bm, CLOTH, T, 0.0)


@model((-0.2, -0.015, -1.2), (0.2, 0.015, 0.0))
def banner():
    """A red cloth banner (getai, or a funeral's) on a short wooden rod with turned knobs, the cloth sewn round the rod
    into a sleeve, a slight wave below; a gold cord from the rod's ends to a loop, the hanging point (z = 0); the
    printed characters go on a plane over the cloth's -Y face, UV 0..1, following its wave."""
    CLOTH = mat("Cloth", lin(0.66, 0.06, 0.05), 0.85)
    ROD = mat("Rod", lin(0.32, 0.18, 0.09), 0.5)
    PRINT = mat("Print", lin(0.74, 0.12, 0.08), 0.8)
    CORD = mat("Cord", lin(0.85, 0.64, 0.22), 0.6)
    ZR, RR, CW, TH = -0.055, 0.009, 0.18, 0.0015       # rod centre, rod radius, cloth half width, cloth thickness
    RW = RR + TH + 0.0004                               # the cloth's outer face round the rod
    ZB, ZS = -1.199, ZR - 0.04                          # bottom of the cloth; where its sleeve is stitched

    def wave(x, z):
        a = 0.008 * smooth((ZS - 0.01 - z) / 0.35)
        return a * (0.7 * sin(2 * pi * (x / 0.6 + (z - ZR) / 0.55) + 0.4) + 0.3 * sin(2 * pi * (z - ZR) / 0.23 + 1.1 + 6 * x))

    path = [(-RW * 0.5 * (1 + cos(pi * (ZR - z) / (ZR - ZS))), z) for z in np.linspace(ZS, ZR, 8)]     # sleeve front
    path = [(0.0, z) for z in np.linspace(ZB, ZS, 110)[:-1]] + path
    path += [(-RW * cos(f), ZR + RW * sin(f)) for f in np.linspace(0, pi, 14)[1:]]                     # over the rod
    path += [(2 * TH + (RW - 2 * TH) * 0.5 * (1 + cos(pi * (ZR - z) / (ZR - ZS))), z) for z in np.linspace(ZR, ZS, 8)[1:]]
    xs = np.linspace(-CW, CW, 31)
    P = np.array([[(x, y + (wave(x, z) if z < ZS + 1e-6 and y <= 0 else 0.0), z) for x in xs] for y, z in path])
    bm = bmesh.new()
    grid(bm, P, (0, -1, 0))
    cloth(bm, CLOTH, TH)
    tube([tuple(p) for p in P[0]], 0.0022, CLOTH)       # the hem

    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.63), rotation=(radians(90), 0, 0))
    o = bpy.context.object
    o.scale = (0.30, 1.0, 1)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=40)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in o.data.vertices:
        v.co.y = wave(v.co.x, v.co.z) - 0.0012
    keep(o, PRINT)

    rod((-0.19, 0, ZR), (0.19, 0, ZR), RR, RR, ROD, 24)
    for s in (-1, 1):
        o = rod((s * 0.186, 0, ZR), (s * 0.2, 0, ZR), 0.0148, 0.0148, ROD, 24)
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = 0.005, 3
        rod((s * 0.181, 0, ZR), (s * 0.186, 0, ZR), 0.0115, 0.0115, ROD, 24)     # the knob's collar
        tube([(s * 0.183, 0, ZR + RR - 0.002), (s * 0.002, 0, -0.012)], 0.0015, CORD)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0055, minor_radius=0.0015, location=(0, 0, -0.007),
                                     rotation=(radians(90), 0, 0), major_segments=20, minor_segments=8)
    active(CORD)


# ---------------------------------------------------------------- street lamp
@model((-0.2, -0.2, 0.0), (0.2, 0.2, 0.14))
def lamp_head():
    """A sodium street-lamp head: a painted cast housing (a lip round the bowl, a shallow dome, the collar its bracket
    clamps on) over a prismatic glass bowl that glows sodium orange."""
    BODY = mat("Body", lin(0.56, 0.58, 0.58), 0.45, 0.3)
    GLOW = mat("Glow", lin(1.0, 0.62, 0.24), 0.3, 0.0, 6.0)
    dome = [(0.2 * cos(a), 0.074 + 0.048 * sin(a)) for a in np.linspace(0, radians(80), 14)]
    lathe([(0, 0.066), (0.186, 0.066), (0.186, 0.051), (0.188, 0.049), (0.196, 0.049), (0.2, 0.053)] + dome +
          [(0.031, 0.1235), (0.03, 0.126), (0.03, 0.136), (0.026, 0.14), (0, 0.14)], BODY, 64)
    bowl = [(0.18 * sin(f), 0.064 * (1 - cos(f))) for f in np.linspace(0, pi / 2, 16)]
    o = lathe(bowl + [(0.18, 0.068), (0, 0.068)], GLOW, 96)
    for v in o.data.vertices:                           # vertical prisms round the bowl
        if 0.006 < v.co.z < 0.062:
            v.co.x, v.co.y = [c * (1 - 0.016 * (1 - abs(sin(12 * atan2(v.co.y, v.co.x))))) for c in (v.co.x, v.co.y)]


for name, (f, lo, hi) in MODELS.items():
    if ONLY is None or name in ONLY or name[4:] in ONLY:
        reset()
        f()
        save(name, lo, hi)
