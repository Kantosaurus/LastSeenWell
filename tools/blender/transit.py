"""Transit at night: a 12 m single-deck electric city bus (lsw_bus), a driverless MRT train's middle car (lsw_mrt_car) and
its leading cab car (lsw_mrt_cab), and a bus stop's arrival board on its post (lsw_pids).
The vehicles are rounded shells lofted from plan outlines stacked up the height, hollowed, with the windows and doors
cut through, so the lit cabins (seats, poles, ceiling light strips) show through the tinted glass.
Metres, front on -Y, bottom at z = 0, centred on x. Each piece is built to its listed box and then fitted to it exactly
(RAW prints the size as built and the fit, which should stay within a percent).
One glTF per piece in OUT_DIR/lsw_<name>/.
Run: blender -b --factory-startup --python tools/blender/transit.py -- <OUT_DIR> [bus,mrt_car,mrt_cab,pids]"""
import bpy, bmesh, sys, os
from math import radians, pi, sin, cos, sqrt
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, export, made

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
ONLY = {n.removeprefix("lsw_") for n in args[1].split(",")} if len(args) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
cl = lambda t: max(0.0, min(1.0, t))
lerp = lambda p, q, t: tuple(a + (b - a) * t for a, b in zip(p, q))


# ---- parts (obj, prism, arc, cyl, rod, bar, tube, plane, save as in street.py) ----
def obj(bm, m, bevel=0.0, segs=3):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m, bevel, segs)


def prism(pts, a0, a1, m, axis="y", bevel=0.0, segs=3):
    """Extrude a closed outline: (x, z) points across y = a0..a1, or with axis 'x', (y, z) points across x."""
    bm = bmesh.new()
    P = (lambda u, w, a: (u, a, w)) if axis == "y" else (lambda u, w, a: (a, u, w))
    A = [bm.verts.new(P(u, w, a0)) for u, w in pts]
    B = [bm.verts.new(P(u, w, a1)) for u, w in pts]
    bm.faces.new(A)
    bm.faces.new(B[::-1])
    n = len(pts)
    for i in range(n):
        bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    return obj(bm, m, bevel, segs)


def arc(cx, cz, r0, r1, a0, a1, n=20):
    """An annular sector (degrees, from +X towards +Z): an outline for prism()."""
    angs = [radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    return [(cx + r1 * cos(a), cz + r1 * sin(a)) for a in angs] + [(cx + r0 * cos(a), cz + r0 * sin(a)) for a in angs[::-1]]


def cyl(r, z0, z1, m, at=(0, 0), verts=24, r2=None, bevel=0.0):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    return active(m, bevel)


def rod(p0, p1, r, m, verts=16, bevel=0.0):
    """A round bar from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    q = d.to_track_quat("Z", "Y" if abs(d.normalized().y) < 0.9 else "X")
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2, rotation=q.to_euler())
    return active(m, bevel)


def bar(p0, p1, w, h, m, bevel=0.0):
    """A flat bar from p0 to p1 (never vertical), w across, h up."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    o = cube((-L / 2, -w / 2, -h / 2), (L / 2, w / 2, h / 2), m, bevel)
    o.rotation_euler = (p1 - p0).to_track_quat("X", "Z").to_euler()
    o.location = (p0 + p1) / 2
    return o


def tube(pts, r, m, res=3):
    """A smooth bent tube through pts, made a mesh at once."""
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps, cu.resolution_u = "3D", r, res, True, 10
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    return keep(bpy.context.object, m)


def plane(x0, x1, z0, z1, y, m):
    """A printable face: UVs 0..1, u along +X, v up, facing -Y."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(radians(90), 0, 0))
    o = bpy.context.object
    o.scale = (x1 - x0, z1 - z0, 1)
    return keep(o, m)


def plane_x(y0, y1, z0, z1, x, m):
    """A printable face on the +X flank: UVs 0..1, u along +Y (reading left to right from outside), v up, facing +X."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, (y0 + y1) / 2, (z0 + z1) / 2), rotation=(radians(90), 0, radians(90)))
    o = bpy.context.object
    o.scale = (y1 - y0, z1 - z0, 1)
    return keep(o, m)


def save(name, W, D, H):
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)   # every part at the world origin
    bpy.ops.object.convert(target="MESH")          # bevels applied: the box is the real one
    vs = [v.co for o in made for v in o.data.vertices]
    mn = [min(v[i] for v in vs) for i in range(3)]
    mx = [max(v[i] for v in vs) for i in range(3)]
    lo, hi = (-W / 2, -D, 0.0), (W / 2, 0.0, H)
    s = [(hi[i] - lo[i]) / (mx[i] - mn[i]) for i in range(3)]
    print("RAW", name, " x ".join(f"{mx[i] - mn[i]:.3f}" for i in range(3)), "fit", " ".join(f"{k:.3f}" for k in s))
    for o in made:
        for v in o.data.vertices:
            v.co = [lo[i] + (v.co[i] - mn[i]) * s[i] for i in range(3)]
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    o = bpy.context.view_layer.objects.active
    o.data.calc_loop_triangles()
    print("DONE", name, f"{W} x {D} x {H}", len(o.data.loop_triangles), "tris", [m.name for m in o.data.materials])


# ---- shells: plan outlines stacked up the height ----
def rrect(w, ya, yb, rf, rr, nc=6, nx=3, e=0.02):
    """A plan outline, anticlockwise from above starting mid-front: x in [-w, w], y in [ya, yb] (ya the front), front
    corners of radius rf, rear rr. Always the same number of points, so outlines stack into a loft; each straight run
    has a point e from either end, so smooth shading stays on the corners."""
    rf, rr = (max(0.004, min(r, w - 0.02, (yb - ya) / 2 - 0.01)) for r in (rf, rr))

    def line(p, q, n):
        L = sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)
        f = min(e / L, 0.25) if L > 1e-9 else 0.25
        return [lerp(p, q, t) for t in [0, f] + [f + (1 - 2 * f) * k / n for k in range(1, n)] + [1 - f]]

    def corner(cx, cy, r, a0):
        return [(cx + r * cos(radians(a0 + 90 * k / nc)), cy + r * sin(radians(a0 + 90 * k / nc))) for k in range(nc)]
    return (line((0, ya), (w - rf, ya), nx) + corner(w - rf, ya + rf, rf, -90) + line((w, ya + rf), (w, yb - rr), 1)
            + corner(w - rr, yb - rr, rr, 0) + line((w - rr, yb), (rr - w, yb), 2 * nx) + corner(rr - w, yb - rr, rr, 90)
            + line((-w, yb - rr), (-w, ya + rf), 1) + corner(rf - w, ya + rf, rf, 180) + line((rf - w, ya), (0, ya), nx))


def loft(rings, m, closed=True, caps=True, bevel=0.0, segs=3):
    """Skin rings of points (all the same length) in order; closed rings, capped at both ends unless caps is False."""
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(V, V[1:]):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps:
        bm.faces.new(V[0][::-1])
        bm.faces.new(V[-1])
    return obj(bm, m, bevel, segs)


def apply(o, md):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=md.name)


def shell(sec, zs, m, t=0.0, bevel=0.0, nc=6):
    """A body lofted from sec(z) = (w, ya, yb, rf, rr) at each z; t: hollowed to a skin that thick (inwards)."""
    o = loft([[(x, y, z) for x, y in rrect(*sec(z), nc=nc)] for z in zs], m, bevel=bevel)
    if t:
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset, s.use_even_offset = t, -1, True
        apply(o, s)
    return o


def cut(o, cutters):
    """Subtract the cutters (taken out of the model) from o."""
    for c in cutters:
        made.remove(c)
    bpy.ops.object.select_all(action="DESELECT")
    for c in cutters:
        c.select_set(True)
    bpy.context.view_layer.objects.active = cutters[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(cutters) > 1:
        bpy.ops.object.join()
    c = bpy.context.view_layer.objects.active
    b = o.modifiers.new("cut", "BOOLEAN")
    b.object, b.operation, b.solver, b.use_self, b.material_mode = c, "DIFFERENCE", "EXACT", True, "INDEX"
    apply(o, b)
    bpy.data.objects.remove(c)
    me = o.data
    while None in list(me.materials):                # the boolean leaves the cutters' empty slot: fold it into Body
        i = list(me.materials).index(None)
        for p in me.polygons:
            if p.material_index >= i:
                p.material_index = 0 if p.material_index == i else p.material_index - 1
        me.materials.pop(index=i)


def paint(o, m, test):
    """Give the faces of o for which test(centre, normal) holds the material m."""
    o.data.materials.append(m)
    k = len(o.data.materials) - 1
    for p in o.data.polygons:
        if test(p.center, p.normal):
            p.material_index = k


def outward(c, n, y0, y1, zc):
    """Is a face (centre c, normal n) on the outside of a hollow body whose axis runs y0..y1 at height zc?"""
    return n.dot(c - Vector((0, min(max(c.y, y0), y1), zc))) > 0


def win_cut(y0, y1, z0, z1, x0, x1, r=0.06):
    """A cutter through a flank: a rounded (y, z) rectangle across x0..x1."""
    zc, hz = (z0 + z1) / 2, (z1 - z0) / 2
    return prism([(y, zc + u) for u, y in rrect(hz, y0, y1, r, r, nc=4, nx=1)], x0, x1, None, axis="x")


def end_cut(x0, x1, z0, z1, y0, y1, r=0.06):
    """A cutter through an end: a rounded (x, z) rectangle across y0..y1."""
    xc, hx = (x0 + x1) / 2, (x1 - x0) / 2
    return prism([(xc + u, z) for u, z in rrect(hx, z0, z1, r, r, nc=4, nx=1)], y0, y1, None)


def resample(pts, M):
    d = [0.0]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2))
    out, j = [], 0
    for k in range(M):
        s = d[-1] * k / (M - 1)
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        out.append(lerp(pts[j], pts[j + 1], (s - d[j]) / (d[j + 1] - d[j]) if d[j + 1] > d[j] else 0))
    return out


def chain(sec, z, inset, f, start, M=40):
    """The stretch of the outline at z (moved inset inwards) round `start` where f(p) <= 0, cut exactly where f
    crosses 0, as M evenly spaced points."""
    w, ya, yb, rf, rr = sec(z)
    ring = rrect(w - inset, ya + inset, yb - inset, rf - inset, rr - inset)
    i0 = min(range(len(ring)), key=lambda i: (ring[i][0] - start[0]) ** 2 + (ring[i][1] - start[1]) ** 2)
    ring = ring[i0:] + ring[:i0]

    def walk(seq):
        out = [seq[0]]
        for p, q in zip(seq, seq[1:]):
            fp, fq = f(p), f(q)
            if fq > 0:
                out.append(lerp(p, q, fp / (fp - fq)))
                break
            out.append(q)
        return out
    return resample(walk([ring[0]] + ring[::-1])[::-1] + walk(ring + [ring[0]])[1:], M)


def skin(sec, zs, inset, f, start, m, M=40):
    """A sheet (glass) hugging the body inset inwards, over the region f <= 0, across the heights zs."""
    return loft([[(x, y, z) for x, y in chain(sec, z, inset, f, start, M)] for z in zs], m, closed=False, caps=False)


def wrap(sec, z0, z1, f, start, o_out, o_in, m, M=40, bevel=0.004, zs=()):
    """A solid band (bumper, lamp) hugging the body between z0 and z1 over f <= 0, from o_in inside the skin to o_out
    outside it; zs: the body's own rows, so it follows any knee in between."""
    rings = []
    for z in zrows(z0, z1, zs):
        a, b = chain(sec, z, -o_out, f, start, M), chain(sec, z, o_in, f, start, M)
        rings.append([(x, y, z) for x, y in a + b[::-1]])
    return loft(rings, m, bevel=bevel, segs=2)


def zrows(z0, z1, zs):
    return [z0] + [z for z in zs if z0 < z < z1] + [z1]


def side_sheet(sec, s, y0, y1, z0, z1, inset, m, zs=()):
    """A sheet on the flank s (+1: +X), inset inwards, following the body's side profile."""
    return loft([[(s * (sec(z)[0] - inset), y, z) for y in (y0, y1)] for z in zrows(z0, z1, zs)], m, closed=False, caps=False)


def side_slab(sec, s, y0, y1, z0, z1, i0, i1, m, zs=(), bevel=0.004, segs=2):
    """A solid panel (a door leaf's part) on the flank s, from i0 to i1 inside the skin, following its profile."""
    rings = []
    for z in zrows(z0, z1, zs):
        xo, xi = s * (sec(z)[0] - i0), s * (sec(z)[0] - i1)
        rings.append([(xo, y0, z), (xo, y1, z), (xi, y1, z), (xi, y0, z)])
    return loft(rings, m, bevel=bevel, segs=segs)


def lathe(prof, at, m, n=32, s=1, closed=False, bevel=0.0):
    """Revolve (r, dx) points round the X axis through `at`; dx runs outwards on the side s (+1: +X)."""
    bm = bmesh.new()
    rows = []
    for r, dx in prof:
        x = at[0] + s * dx
        rows.append([bm.verts.new((x, at[1], at[2]))] if r < 1e-6 else
                    [bm.verts.new((x, at[1] + r * cos(2 * pi * k / n), at[2] + r * sin(2 * pi * k / n))) for k in range(n)])
    for a, b in list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else []):
        for k in range(n):
            j = (k + 1) % n
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[j], b[0]))
            else:
                bm.faces.new((a[k], a[j], b[j], b[k]))
    return obj(bm, m, bevel)


def fbox(s, a, b, y0, y1, z0, z1, m, bevel=0.0):
    """A box on the flank s (+1: +X) from x = s*a to s*b."""
    x0, x1 = sorted((s * a, s * b))
    return cube((x0, y0, z0), (x1, y1, z1), m, bevel)


def glass_mat():
    return mat("Glass", lin(0.05, 0.06, 0.07), 0.06, 0.0, alpha=0.6)


# ---- the arrival board ----
def pids():
    """LTA's bus-stop arrival board: a landscape LED panel in a dark powder-coated housing on a round steel post."""
    reset()
    STEEL = mat("Steel", lin(0.62, 0.63, 0.64), 0.38, 0.3)
    FRAME = mat("Frame", lin(0.13, 0.135, 0.14), 0.45, 0.2)
    SCREEN = mat("Screen", lin(0.012, 0.012, 0.014), 0.08)
    Y = -0.05
    cyl(0.046, 0.0, 1.99, STEEL, (0, Y), 32)                          # the post
    cyl(0.05, 0.0, 0.07, STEEL, (0, Y), 32, bevel=0.004)              # its foot collar, grouted into the pavement
    cyl(0.05, 1.90, 1.99, STEEL, (0, Y), 32, bevel=0.004)             # the top clamp collar
    for z in (1.925, 1.965):
        for sx in (-1, 1):                                             # the clamp's bolt heads, on its ears
            rod((sx * 0.049, Y, z), (sx * 0.058, Y, z), 0.008, STEEL, 6)
    cube((-0.12, -0.08, 1.99), (0.12, -0.02, 2.005), STEEL, 0.003)    # saddle plate under the board
    cube((-0.5, -0.077, 2.0), (0.5, -0.02, 2.62), FRAME, 0.008)       # the housing
    for x0, x1, z0, z1 in ((-0.5, 0.5, 2.0, 2.045), (-0.5, 0.5, 2.575, 2.62), (-0.5, -0.455, 2.045, 2.575), (0.455, 0.5, 2.045, 2.575)):
        cube((x0, -0.08, z0), (x1, -0.074, z1), FRAME, 0.003)         # the front bezel round the glass
    cube((-0.46, -0.0765, 2.04), (0.46, -0.074, 2.58), FRAME)         # recess behind the glass
    plane(-0.455, 0.455, 2.045, 2.575, -0.0768, SCREEN)               # the dark glass face, UVs over it
    cube((-0.49, -0.021, 2.01), (0.49, -0.017, 2.61), FRAME, 0.003)   # the back cover, a seam proud
    for x in (-0.44, 0.44):
        for z in (2.03, 2.59):                                         # its screws
            rod((x, -0.017, z), (x, -0.015, z), 0.005, STEEL, 8)
    cube((-0.485, -0.076, 2.62 - 0.004), (0.485, -0.021, 2.62), FRAME, 0.002)   # drip lip along the top
    save("lsw_pids", 1.00, 0.10, 2.62)


# ---- the bus ----
BW, BYA, BYB, BZ1, BRT = 1.25, -11.75, -0.035, 3.0, 0.24     # half-width, nose, tail, roof, roof-edge radius


def bus_sec(z):
    """Plan at height z: a rounded rectangle, the windscreen raked back 6 cm, a 24 cm radius all round the roof."""
    ya = BYA + 0.06 * cl((z - 0.95) / 1.81)
    s = 0.0 if z <= BZ1 - BRT else BRT - sqrt(max(BRT * BRT - (z - BZ1 + BRT) ** 2, 0.0))
    return BW - s, ya + s, BYB - s, 0.20 - s, 0.16 - s


def bus():
    """A 12 m low-floor electric city bus as run in Singapore: white with a green skirt, a wrap-round windscreen under
    a destination display, a continuous tinted window band, two glazed double doors on the kerb (+X) side, the driver on
    -X, a battery and air-con pod on the roof, mirrors on stalks. Front at -Y."""
    reset()
    BODY = mat("Body", lin(0.93, 0.93, 0.92), 0.3, 0.1)
    LIVERY = mat("Livery", lin(0.36, 0.62, 0.16), 0.35, 0.1)
    GLASS = glass_mat()
    TRIM = mat("Trim", lin(0.035, 0.035, 0.04), 0.55)
    TYRE = mat("Tyre", lin(0.03, 0.03, 0.03), 0.85)
    RIM = mat("Rim", lin(0.7, 0.71, 0.72), 0.35, 0.3)
    SEAT = mat("Seat", lin(0.22, 0.2, 0.42), 0.8)
    CABIN = mat("Cabin", lin(1.0, 0.93, 0.82), 0.4, 0.0, 4.0)
    HEAD = mat("Head", lin(1.0, 0.98, 0.95), 0.2, 0.0, 6.0)
    TAIL = mat("Tail", lin(0.85, 0.03, 0.02), 0.3, 0.0, 4.0)
    SIGN = mat("Sign", lin(1.0, 0.62, 0.1), 0.4, 0.0, 3.0)
    POLE = mat("Pole", lin(0.75, 0.76, 0.77), 0.35, 0.3)
    W, FA, RA = BW, -9.3, -3.0                                   # half-width, front and rear axle lines
    zs = [0.28, 0.30, 0.95, 2.74] + [BZ1 - BRT + BRT * sin(radians(a)) for a in (0, 15, 30, 45, 60, 75, 90)]
    body = shell(bus_sec, zs, BODY, t=0.04)
    doors = ((-11.30, -10.15), (-6.35, -5.15))                   # front door ahead of the front wheels, middle door
    bands = {-1: [(-11.30, -0.35)], 1: [(-10.05, -6.45), (-5.05, -0.35)]}
    SILL, HEAD_Z = 1.18, 2.72
    cutters = [end_cut(-2, 2, 0.98, 2.40, -12.5, -11.42, 0.05),   # windscreen, wrapping round both corners
               end_cut(-0.92, 0.92, 2.48, 2.76, -12.5, -11.60, 0.03),   # destination display
               end_cut(-0.85, 0.85, 1.70, 2.62, -0.3, 0.3, 0.08)]       # rear window
    for s, bs in bands.items():
        for y0, y1 in bs:
            cutters.append(win_cut(y0, y1, SILL, HEAD_Z, *sorted((s * (W - 0.2), s * (W + 0.2))), 0.06))
    for y0, y1 in doors:
        cutters.append(win_cut(y0, y1, 0.34, HEAD_Z, W - 0.2, W + 0.2, 0.04))
    for ay, depth in ((FA, 0.36), (RA, 0.66)):                  # wheel arches; the rear ones clear twin tyres
        for s in (-1, 1):
            x0, x1 = sorted((s * (W - depth), s * (W + 0.2)))
            cutters.append(rod((x0, ay, 0.5), (x1, ay, 0.5), 0.58, None, 48))
    cut(body, cutters)
    paint(body, LIVERY, lambda c, n: c.z < 0.95 and outward(c, n, -10.5, -1.25, 1.6))
    bv = body.modifiers.new("b", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.006, 2, "ANGLE"

    # glass: the windscreen bent round the nose, the window bands, the rear window
    skin(bus_sec, [0.95, 1.4, 1.9, 2.43], 0.015, lambda p: p[1] + 11.40, (0, BYA), GLASS, 48)
    for s, bs in bands.items():
        for y0, y1 in bs:
            side_sheet(bus_sec, s, y0 - 0.03, y1 + 0.03, SILL - 0.03, HEAD_Z + 0.03, 0.015, GLASS)
            n = max(1, round((y1 - y0) / 1.25))
            for k in range(1, n):                                 # thin black pillars behind the glass
                y = y0 + (y1 - y0) * k / n
                fbox(s, W - 0.034, W - 0.022, y - 0.03, y + 0.03, SILL - 0.02, HEAD_Z + 0.02, TRIM)
    cube((-0.87, BYB - 0.016, 1.68), (0.87, BYB - 0.014, 2.64), GLASS)
    # the glazed double doors, each leaf framed in black with a mid rail
    for y0, y1 in doors:
        ym = (y0 + y1) / 2
        for a, b in ((y0 + 0.008, ym - 0.002), (ym + 0.002, y1 - 0.008)):
            for z0, z1 in ((0.355, 0.50), (1.04, 1.10), (2.60, 2.705)):
                side_slab(bus_sec, 1, a, b, z0, z1, 0.008, 0.04, TRIM)
            for c, d in ((a, a + 0.06), (b - 0.06, b)):
                side_slab(bus_sec, 1, c, d, 0.50, 2.60, 0.008, 0.04, TRIM)
            for z0, z1 in ((0.49, 1.05), (1.09, 2.61)):
                side_sheet(bus_sec, 1, a + 0.05, b - 0.05, z0, z1, 0.022, GLASS)
        cube((W - 0.004, ym - 0.012, 0.50), (W + 0.004, ym + 0.012, 2.60), TRIM, 0.004)    # the meeting rubbers
    # the destination display, recessed above the windscreen; a small side one in the first window behind the door
    cube((-0.95, -11.665, 2.45), (0.95, -11.60, 2.79), TRIM)
    plane(-0.90, 0.90, 2.50, 2.74, -11.67, SIGN)
    cube((W - 0.08, -9.98, 2.33), (W - 0.052, -9.02, 2.63), TRIM)
    plane_x(-9.95, -9.05, 2.36, 2.60, W - 0.05, SIGN)

    # bumpers, lamps, wipers, plates, rubbing strips
    front, rear = (0, BYA), (0, BYB)
    wrap(bus_sec, 0.29, 0.52, lambda p: p[1] - (BYA + 0.45), front, 0.025, 0.01, TRIM, 36)
    wrap(bus_sec, 0.29, 0.50, lambda p: -0.40 - p[1], rear, 0.025, 0.01, TRIM, 36)
    for s in (-1, 1):
        f = lambda p, s=s: max(0.60 - s * p[0], p[1] - (BYA + 0.27))
        c = (s * 1.15, BYA + 0.05)
        wrap(bus_sec, 0.60, 0.86, f, c, 0.006, 0.01, TRIM, 24)                   # headlamp housing
        for z0, z1 in ((0.645, 0.675), (0.745, 0.805)):                          # LED light bars: DRL, dipped beam
            wrap(bus_sec, z0, z1, lambda p, s=s: max(0.66 - s * p[0], p[1] - (BYA + 0.24)), c, 0.012, 0.0, HEAD, 16, 0.0)
        g = lambda p, s=s: max(0.93 - s * p[0], -0.26 - p[1])
        wrap(bus_sec, 0.55, 1.52, g, (s * 1.2, BYB - 0.05), 0.006, 0.01, TRIM, 24)    # tail lamp housing
        wrap(bus_sec, 0.62, 1.45, lambda p, s=s: max(0.97 - s * p[0], -0.22 - p[1]), (s * 1.2, BYB - 0.05), 0.012, 0.0, TAIL, 16, 0.0)
    for x0, x1 in ((-0.25, 0.25),):
        cube((x0, BYA - 0.05, 0.36), (x1, BYA - 0.034, 0.47), RIM, 0.004)    # front plate
        cube((x0, BYB + 0.034, 0.56), (x1, BYB + 0.05, 0.67), RIM, 0.004)    # rear plate, above the bumper
    for px, a in ((-0.78, 8), (0.10, 10)):                                    # wipers parked on the lower windscreen
        p0 = Vector((px, BYA + 0.004 - 0.012, 1.03))
        bar(p0, p0 + Vector((cos(radians(a)), 0, sin(radians(a)))) * 0.74, 0.014, 0.012, TRIM, 0.003)
        rod((px, BYA - 0.02, 1.03), (px, BYA + 0.01, 1.03), 0.02, TRIM, 12)    # the spindle
    for s, segs in ((1, [(-8.60, -6.45), (-5.05, -3.70), (-2.30, -0.30)]), (-1, [(-11.40, -9.95), (-8.60, -3.70), (-2.30, -0.30)])):
        for y0, y1 in segs:
            fbox(s, W - 0.01, W + 0.012, y0, y1, 0.56, 0.62, TRIM, 0.005)
    # mirrors on stalks from the roof's front corners
    for s in (-1, 1):
        tube([(s * 1.10, -11.62, 2.84), (s * 1.19, -11.80, 2.89), (s * 1.245, -11.93, 2.80), (s * 1.25, -11.965, 2.56)], 0.018, TRIM)
        cube((s * 1.10 - 0.05, -11.70, 2.80), (s * 1.10 + 0.05, -11.58, 2.88), TRIM, 0.01)
        fbox(s, 1.13, 1.275, -12.0, -11.93, 2.06, 2.56, TRIM, 0.025)
    # the roof pod: air-con at the front, battery packs behind, grilles and seams
    def pod(z):
        s = 0.0 if z <= 3.196 else 0.1 - sqrt(max(0.01 - (z - 3.196) ** 2, 0.0))
        return 0.98 - s, -10.35 + 0.30 * cl((z - 2.96) / 0.336) + s, -1.3 - s, 0.40 - s, 0.30 - s
    shell(pod, [2.96, 3.17, 3.196] + [3.196 + 0.1 * sin(radians(a)) for a in (15, 30, 45, 60, 75, 90)], BODY, bevel=0.004)
    for y0 in (-9.7, -8.85):
        cube((-0.72, y0, 3.29), (-0.12, y0 + 0.7, 3.30), TRIM, 0.003)       # air-con grilles
        cube((0.12, y0, 3.29), (0.72, y0 + 0.7, 3.30), TRIM, 0.003)
    for y in (-7.9, -5.8, -3.7):
        cube((-0.9, y - 0.006, 3.0), (0.9, y + 0.006, 3.298), TRIM)            # seams between the battery modules

    # wheels: tyres with tread grooves, steel rims with nuts; twin tyres at the back
    tyre = [(0.29, -0.125), (0.33, -0.135), (0.40, -0.142), (0.455, -0.135), (0.488, -0.115), (0.5, -0.085), (0.5, -0.06),
            (0.49, -0.055), (0.49, -0.04), (0.5, -0.035), (0.5, -0.008), (0.49, -0.004), (0.49, 0.004), (0.5, 0.008), (0.5, 0.035),
            (0.49, 0.04), (0.49, 0.055), (0.5, 0.06), (0.5, 0.085), (0.488, 0.115), (0.455, 0.135), (0.40, 0.142), (0.33, 0.135), (0.29, 0.125)]
    rim = [(0.29, 0.125), (0.282, 0.133), (0.27, 0.122), (0.255, 0.08), (0.20, 0.068), (0.16, 0.072), (0.11, 0.072), (0.10, 0.10),
           (0.075, 0.112), (0.0, 0.112)]
    for s in (-1, 1):
        for ay, xs in ((FA, (1.06,)), (RA, (1.08, 0.78))):
            for k, x in enumerate(xs):
                lathe(tyre, (s * x, ay, 0.5), TYRE, 32, s, closed=True)
                if k == 0:
                    lathe(rim, (s * x, ay, 0.5), RIM, 32, s)
                    for j in range(10):
                        a = 2 * pi * j / 10
                        p = (s * (x + 0.07), ay + 0.165 * cos(a), 0.5 + 0.165 * sin(a))
                        rod(p, (p[0] + s * 0.025, p[1], p[2]), 0.014, RIM, 6)
    # wheelhouses: black liners round the arches, closed on the inside
    for ay, depth in ((FA, 0.36), (RA, 0.66)):
        for s in (-1, 1):
            x0, x1 = sorted((s * (W - depth), s * (W - 0.006)))
            prism(arc(ay, 0.5, 0.575, 0.585, -20, 200, 32), x0, x1, TRIM, axis="x")
            xp = sorted((s * (W - depth - 0.01), s * (W - depth)))
            prism([(ay + 0.585 * cos(radians(a)), 0.5 + 0.585 * sin(radians(a))) for a in range(-20, 201, 10)], *xp, TRIM, axis="x")

    # inside: floor, wheelchair bay, seats, poles, ceiling ducts with light strips, the driver's place
    cube((-0.58, -11.60, 0.30), (0.58, -0.08, 0.345), TRIM)
    for s in (-1, 1):
        for y0, y1, x0 in ((-11.60, -9.95, 0.58), (-9.95, -8.65, 0.58), (-8.65, -3.65, 0.58), (-2.35, -0.08, 0.58)):
            x1 = 0.88 if y0 == -9.95 else 1.205
            fbox(s, x0, x1, y0, y1, 0.30, 0.345, TRIM)

    def seat(x0, x1, yc, z=0.78):
        a = cube((x0, yc - 0.2, z), (x1, yc + 0.22, z + 0.07), SEAT, 0.025)
        b = cube((x0, -0.035, 0), (x1, 0.035, 0.62), SEAT, 0.025)
        a.modifiers["b"].segments = b.modifiers["b"].segments = 2
        b.rotation_euler = (radians(-8), 0, 0)
        b.location = (0, yc + 0.22, z + 0.04)

    rows = {-1: [-10.05, -8.40, -7.62, -6.84, -4.60, -3.82, -2.26, -1.48, -0.70],
            1: [-8.40, -7.62, -6.84, -4.60, -3.82, -2.26, -1.48, -0.70]}
    for s, ys in rows.items():
        for k, yc in enumerate(ys):
            for a, b in ((0.36, 0.77), (0.78, 1.18)):
                seat(*sorted((s * a, s * b)), yc)
            rod((s * 0.40, yc, 0.345), (s * 0.40, yc, 0.78), 0.022, POLE, 12)        # pedestal
            rod((s * 0.37, yc + 0.27, 1.40), (s * 0.60, yc + 0.27, 1.40), 0.012, POLE, 10)   # grab handle on the back
            if k % 2 == 0:
                rod((s * 0.345, yc + 0.30, 0.345), (s * 0.345, yc + 0.30, 2.93), 0.018, POLE, 12)
    for y in (-10.25, -6.45, -5.05):                                        # poles at the doors
        rod((0.92, y, 0.345), (0.92, y, 2.90), 0.018, POLE, 12)
    for s in (-1, 1):
        rod((s * 0.45, -10.4, 2.52), (s * 0.45, -0.9, 2.52), 0.016, POLE, 12)        # ceiling grab rails
        fbox(s, 0.80, 1.12, -10.45, -0.30, 2.66, 2.90, BODY, 0.02)                     # air duct along the ceiling
        fbox(s, 0.95, 1.15, -10.40, -0.35, 2.615, 2.665, CABIN, 0.006)                 # its light strip
    cube((-1.205, -10.47, 0.345), (-0.40, -10.43, 1.15), TRIM, 0.01)             # driver's cab partition, glazed above
    cube((-1.205, -10.468, 1.15), (-0.40, -10.432, 1.85), GLASS)
    cube((-0.43, -10.48, 0.345), (-0.39, -10.42, 1.88), POLE, 0.008)
    cube((-1.2, -11.66, 0.72), (1.2, -11.40, 1.02), TRIM, 0.03)                  # dashboard ledge
    cube((-1.18, -11.55, 1.0), (-0.32, -11.25, 1.16), TRIM, 0.03)                # instrument binnacle
    bpy.ops.mesh.primitive_torus_add(major_segments=24, minor_segments=8, major_radius=0.23, minor_radius=0.018, location=(-0.72, -11.05, 1.12), rotation=(radians(-28), 0, 0))
    active(TRIM)
    rod((-0.72, -11.05, 1.12), (-0.72, -11.35, 0.72), 0.03, TRIM, 12)
    seat(-0.95, -0.49, -10.75, 0.72)
    cube((-0.86, -10.48, 1.40), (-0.58, -10.43, 1.62), SEAT, 0.02)               # driver's headrest
    save("lsw_bus", 2.55, 12.00, 3.30)


# ---- the MRT cars ----
def _mrt_profile():
    """(z, half-width) up the car's flank, round the cant rail and over the roof."""
    p = [(0.98, 1.50), (1.04, 1.545), (1.12, 1.568), (1.40, 1.588), (1.74, 1.598), (1.92, 1.600), (2.40, 1.597),
         (2.90, 1.586), (3.06, 1.574)]
    r = 0.28
    p += [(3.06 + r * sin(radians(a)), 1.574 - r + r * cos(radians(a))) for a in (12, 24, 36, 48, 60, 69)]
    z0, w0, top = p[-1][0], p[-1][1], 3.58
    R = (w0 * w0 + (top - z0) ** 2) / (2 * (top - z0))           # the roof: one big arc to the crown
    return p + [(top - (R - sqrt(R * R - w * w)), w) for w in (1.15, 0.9, 0.62, 0.35)]


MP = _mrt_profile()
NOSE = [(0.98, -22.985, 0.70), (1.45, -22.985, 0.74), (1.75, -22.93, 0.77), (2.0, -22.85, 0.80), (2.4, -22.69, 0.82),
        (2.8, -22.49, 0.84), (3.06, -22.33, 0.85)]              # the cab's nose: (z, front, plan corner radius)
DOORS = [-0.2 - 2.75 - k * 5.7 for k in range(4)]               # door centres, 1.45 m openings


def interp(tab, z, i=1):
    for a, b in zip(tab, tab[1:]):
        if z <= b[0]:
            return a[i] + (b[i] - a[i]) * cl((z - a[0]) / (b[0] - a[0]))
    return tab[-1][i]


def mrt_w(z):
    return interp(MP, z)


def car_sec(z):
    return mrt_w(z), -22.8, -0.2, 0.10, 0.10


def cab_sec(z):
    """The nose leans back from the anticlimber to the roof and rounds over into it."""
    if z <= 3.06:
        ya = interp(NOSE, z)
    else:
        t = cl((z - 3.06) / 0.52)
        ya = -22.33 + 0.6 * (1 - sqrt(1 - t * t)) + 0.35 * t
    return mrt_w(z), ya, -0.2, interp(NOSE, z, 2), 0.10


def mrt(cab):
    """A driverless MRT car (Singapore's newer lines): a stainless shell with rounded cant rails and roof, a line-colour
    stripe under the windows, four bi-parting plug doors a side, longitudinal benches and a lit ceiling inside, two
    bogies, underframe equipment, roof air-con. cab: the leading car, its -Y end a sloped, rounded nose."""
    reset()
    BODY = mat("Body", lin(0.78, 0.79, 0.80), 0.32, 0.3)
    STRIPE = mat("Stripe", lin(0.45, 0.16, 0.55), 0.4, 0.1)
    GLASS = glass_mat()
    DOOR = mat("Door", lin(0.70, 0.71, 0.72), 0.35, 0.25)
    TRIM = mat("Trim", lin(0.035, 0.035, 0.04), 0.55)
    BOGIE = mat("Bogie", lin(0.11, 0.11, 0.115), 0.6, 0.2)
    SEAT = mat("Seat", lin(0.22, 0.33, 0.52), 0.6)
    CABIN = mat("Cabin", lin(1.0, 0.97, 0.92), 0.4, 0.0, 4.0)
    if cab:
        HEAD = mat("Head", lin(1.0, 0.98, 0.95), 0.2, 0.0, 6.0)
        SIGN = mat("Sign", lin(1.0, 0.62, 0.1), 0.4, 0.0, 3.0)
    sec = cab_sec if cab else car_sec
    zs = sorted({z for z, _ in MP} | {1.0, 1.45, 1.75, 2.0, 2.8})
    body = shell(sec, zs, BODY, t=0.04, nc=8 if cab else 6)
    wz = [z for z, _ in MP]
    HW = 0.725
    bays = [(DOORS[k + 1] + HW + 0.25, DOORS[k] - HW - 0.25) for k in range(3)] + [(DOORS[0] + HW + 0.25, -0.5)]
    if not cab:
        bays.append((-22.5, DOORS[3] - HW - 0.25))
    cutters = []
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.3, s * 1.8))
        for d in DOORS:
            cutters.append(win_cut(d - HW, d + HW, 1.12, 3.02, x0, x1, 0.05))
        for y0, y1 in bays:
            n = 2 if y1 - y0 > 2.5 else 1
            for k in range(n):
                a = y0 + (y1 - y0 + 0.15) * k / n
                cutters.append(win_cut(a, a + (y1 - y0 + 0.15) / n - 0.15, 2.00, 2.92, x0, x1, 0.08))
    if cab:
        cutters.append(end_cut(-1.28, 1.28, 1.98, 3.02, -23.5, -21.6, 0.12))
    cut(body, cutters)
    paint(body, STRIPE, lambda c, n: 1.74 < c.z < 1.92 and outward(c, n, -21.5, -1.5, 2.2))
    bv = body.modifiers.new("b", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.006, 1, "ANGLE"

    # glass in the window bays; the doors: plug leaves with tall windows, the stripe carried across, rubber nosings
    for s in (-1, 1):
        for y0, y1 in bays:
            side_sheet(sec, s, y0 - 0.03, y1 + 0.03, 1.97, 2.95, 0.015, GLASS, wz)
        for d in DOORS:
            for a, b in ((d - HW + 0.006, d - 0.002), (d + 0.002, d + HW - 0.006)):
                for z0, z1, m in ((1.125, 1.74, DOOR), (1.74, 1.92, STRIPE), (1.92, 1.97, DOOR), (2.86, 3.015, DOOR)):
                    side_slab(sec, s, a, b, z0, z1, 0.006, 0.04, m, wz, segs=1)
                for c, e in ((a, a + 0.09), (b - 0.09, b)):
                    side_slab(sec, s, c, e, 1.97, 2.86, 0.006, 0.04, DOOR, wz, segs=1)
                side_sheet(sec, s, a + 0.08, b - 0.08, 1.96, 2.87, 0.022, GLASS, wz)
            side_slab(sec, s, d - 0.01, d + 0.01, 1.125, 3.015, 0.0, 0.03, TRIM, wz, 0.003)
            fbox(s, 1.50, 1.56, d - HW - 0.06, d + HW + 0.06, 3.04, 3.09, TRIM, 0.004)      # door header inside
    if cab:   # the windscreen bent round the nose, the destination strip behind its top, lamps, anticlimber, deflector
        skin(cab_sec, [1.95, 2.2, 2.45, 2.7, 2.9, 3.05], 0.015, lambda p: abs(p[0]) - 1.30, (0, -23.0), GLASS, 44)
        cube((-0.62, -22.30, 2.78), (0.62, -22.26, 2.99), TRIM)
        plane(-0.58, 0.58, 2.81, 2.96, -22.305, SIGN)
        for s in (-1, 1):
            c = (s * 0.6, -23.0)
            wrap(cab_sec, 1.36, 1.56, lambda p, s=s: max(0.38 - s * p[0], s * p[0] - 0.98), c, 0.006, 0.01, TRIM, 24, zs=zs)
            for z0, z1 in ((1.40, 1.43), (1.47, 1.52)):
                wrap(cab_sec, z0, z1, lambda p, s=s: max(0.45 - s * p[0], s * p[0] - 0.92), c, 0.012, 0.0, HEAD, 16, 0.0, zs)
        wrap(cab_sec, 1.0, 1.24, lambda p: p[1] - (-22.985 + 0.95), (0, -23.0), 0.012, 0.01, TRIM, 40, zs=zs)   # anticlimber
        prism([(-0.62, 0.99), (0.62, 0.99), (0.50, 0.42), (-0.50, 0.42)], -22.90, -22.86, BOGIE, bevel=0.01)
        for s in (-1, 1):
            rod((s * 0.4, -22.86, 0.5), (s * 0.4, -22.45, 0.97), 0.03, BOGIE, 12)        # its braces
        cube((-1.1, -22.75, 1.12), (1.1, -22.0, 1.85), TRIM, 0.02)                  # covered emergency console

    # ends: gangway bellows and drawbars
    for yw, ye in ((-0.22, 0.0),) + (() if cab else ((-22.78, -23.0),)):
        rings = []
        for k in range(7):
            o = 0.025 if k % 2 else 0.0
            y = yw + (ye - yw) * k / 6
            rings.append([(x, y, z) for x, z in rrect(0.62 + o, 1.12 - o, 3.08 + o, 0.15 + o, 0.15 + o, nc=4, nx=2)])
        loft(rings, TRIM, caps=False)
        yi = ye - 0.03 if ye > yw else ye + 0.03
        f = [[(x, y, z) for x, z in rrect(0.62 + o, 1.12 - o, 3.08 + o, 0.15 + o, 0.15 + o, nc=4, nx=2)]
             for y, o in ((yi, 0.035), (ye, 0.035), (ye, -0.04), (yi, -0.04), (yi, 0.035))]
        loft(f, TRIM, caps=False)                                                    # its end frame
        d = 1 if ye > yw else -1                                                     # +1: the y = 0 end
        y0, y1 = sorted((yw + d * 0.02, yw + d * 0.032))
        cube((-0.58, y0, 1.14), (0.58, y1, 3.06), TRIM)                              # the dark passage behind it
        y0, y1 = sorted((yw - d * 0.6, ye))
        cube((-0.12, y0, 0.72), (0.12, y1, 0.92), BOGIE, 0.01)                       # drawbar
        y0, y1 = sorted((yw - d * 0.3, yw - d * 1.0))
        cube((-0.3, y0, 0.66), (0.3, y1, 0.975), BOGIE, 0.01)                        # its draft gear box

    # bogies: wheelsets, axle boxes, springs, side frames, air springs, motors; underframe equipment
    wheel = [(0.09, -0.07), (0.30, -0.035), (0.385, -0.06), (0.43, -0.068), (0.43, -0.055), (0.41, -0.035), (0.405, 0.065),
             (0.37, 0.068), (0.32, 0.035), (0.12, 0.05), (0.09, 0.08)]
    for yc in (-3.5, -19.5):
        for ay in (yc - 1.25, yc + 1.25):
            rod((-0.86, ay, 0.43), (0.86, ay, 0.43), 0.085, BOGIE, 16)
            dm = 1 if ay < yc else -1
            cube((-0.55, ay + dm * 0.25 - 0.2, 0.28), (0.55, ay + dm * 0.25 + 0.2, 0.62), BOGIE, 0.02)   # motor
            for s in (-1, 1):
                lathe(wheel, (s * 0.75, ay, 0.43), BOGIE, 24, s, closed=True)
                fbox(s, 0.86, 1.06, ay - 0.17, ay + 0.17, 0.30, 0.56, BOGIE, 0.015)
                cyl(0.075, 0.56, 0.68, BOGIE, (s * 0.96, ay), 16)
                fbox(s, 0.60, 0.70, ay - dm * 0.5 - 0.08, ay - dm * 0.5 + 0.08, 0.36, 0.62, BOGIE, 0.01)  # brake unit
        for s in (-1, 1):
            pts = [(-1.62, 0.56), (-1.62, 0.78), (-0.75, 0.78), (-0.55, 0.70), (0.55, 0.70), (0.75, 0.78), (1.62, 0.78),
                   (1.62, 0.56), (0.80, 0.56), (0.55, 0.48), (-0.55, 0.48), (-0.80, 0.56)]
            prism([(yc + y, z) for y, z in pts], *sorted((s * 0.92, s * 1.08)), BOGIE, axis="x", bevel=0.01)
            cyl(0.22, 0.70, 0.97, TRIM, (s * 1.0, yc), 24, bevel=0.03)
        cube((-0.92, yc - 0.22, 0.50), (0.92, yc + 0.22, 0.70), BOGIE, 0.015)
    for y0, y1 in ((-5.7, -8.2), (-8.5, -10.6), (-11.0, -13.8), (-14.1, -17.3)):
        for s in (-1, 1):
            fbox(s, 0.15, 1.35, y1, y0, 0.52, 0.97, TRIM, 0.012)
    for s in (-1, 1):
        rod((s * 0.55, -6.0, 0.66), (s * 0.55, -8.0, 0.66), 0.15, BOGIE, 20)              # air reservoirs

    # roof air-con units
    for yc in ((-4.0, -18.5) if cab else (-4.0, -19.0)):
        def ac(z, yc=yc):
            s = 0.0 if z <= 3.65 else 0.05 - sqrt(max(0.0025 - (z - 3.65) ** 2, 0.0))
            return 0.85 - s, yc - 1.6 + s, yc + 1.6 - s, 0.25 - s, 0.25 - s
        shell(ac, [3.46, 3.63, 3.65] + [3.65 + 0.05 * sin(radians(a)) for a in (30, 60, 90)], BODY, bevel=0.003)
        cube((-0.62, yc - 1.3, 3.694), (-0.08, yc - 0.15, 3.70), TRIM, 0.002)
        cube((0.08, yc - 1.3, 3.694), (0.62, yc - 0.15, 3.70), TRIM, 0.002)
        for x in (-0.4, 0.4):
            cyl(0.27, 3.692, 3.70, TRIM, (x, yc + 0.75), 32)

    # inside: floor, benches, poles and rails, light strips
    y_front = -22.0 if cab else -22.7
    cube((-1.52, y_front, 1.08), (1.52, -0.30, 1.12), TRIM)
    if cab:
        cube((-1.0, -22.8, 1.08), (1.0, y_front, 1.12), TRIM)
    for y0, y1 in bays:
        a, b = y0 - 0.13, y1 + 0.13
        if b - a > 2.5 or not cab or y0 > -5:
            for s in (-1, 1):
                fbox(s, 1.08, 1.53, a, b, 1.52, 1.60, SEAT, 0.02)
                fbox(s, 1.12, 1.53, a + 0.02, b - 0.02, 1.13, 1.52, BODY, 0.01)
                fbox(s, 1.47, 1.545, a, b, 1.60, 2.03, SEAT, 0.02)
                for y in (a - 0.06, b + 0.06):
                    rod((s * 1.0, y, 1.12), (s * 1.0, y, 3.38), 0.018, BODY, 12)
                rod((s * 1.0, a - 0.06, 2.95), (s * 1.0, b + 0.06, 2.95), 0.016, BODY, 12)
    for d in DOORS:
        rod((0, d, 1.12), (0, d, 3.52), 0.02, BODY, 12)
    for s in (-1, 1):
        fbox(s, 0.45, 0.70, y_front + 0.1, -0.5, 3.40, 3.44, CABIN, 0.006)
        fbox(s, 1.22, 1.42, y_front + 0.1, -0.5, 3.10, 3.15, CABIN, 0.006)
    save("lsw_mrt_cab" if cab else "lsw_mrt_car", 3.20, 23.00, 3.70)


def mrt_car():
    mrt(False)


def mrt_cab():
    mrt(True)


for f in (pids, bus, mrt_car, mrt_cab):
    if ONLY is None or f.__name__ in ONLY:
        f()
